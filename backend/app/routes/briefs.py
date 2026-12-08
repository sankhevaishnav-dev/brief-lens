import re
import json

from fastapi import APIRouter, HTTPException
from google.genai import errors

from app.schemas.brief import BriefRequest, BriefAnalysisResponse
from app.services.ai_service import analyze_with_ai

router = APIRouter(
    prefix="/api/briefs",
    tags=["Brief Analysis"]
)

PROJECT_TERMS = re.compile(
    r"\b(website|web site|webpage|web page|web app|application|"
    r"software|app|e-commerce|ecommerce|portfolio|landing page|"
    r"online store|storefront|project|build|create|develop|design|"
    r"feature|deliverable|client|business site|business website|"
    r"mobile app|dashboard|api|platform|booking system|system|tool|automation|automate|workflow|campaign|copywriting|content writing|logo design|graphic design|brand identity)\b",
    re.IGNORECASE,
)


@router.post("/analyze", response_model=BriefAnalysisResponse)
def analyze_brief(request: BriefRequest):
    original_text = request.original_request.strip()

    # Reject greetings and unrelated text before spending an AI request.
    if not PROJECT_TERMS.search(original_text):
        raise HTTPException(
            status_code=422,
            detail="Please enter a project request (for example, a website, app, or software requirement).",
        )

    try:
        result = analyze_with_ai(original_text)
        result["original_request"] = original_text
        return result

    except errors.APIError as error:
        print(f"Brief analysis provider error ({type(error).__name__}); provider details redacted.")
        status_code = getattr(error, "code", None)
        if status_code in (408, 429, 500, 502, 503, 504):
            raise HTTPException(
                status_code=503,
                detail=(
                    "AI analysis is temporarily unavailable because the configured "
                    "provider is busy. Your request is still in the input box; "
                    "please try again shortly."
                ),
                headers={"Retry-After": "30"},
            ) from error
        raise HTTPException(
            status_code=502,
            detail="The AI provider could not complete this analysis. Please try again later.",
        ) from error

    except Exception as error:
        print(f"Brief analysis failed ({type(error).__name__}); exception details redacted.")
        raise HTTPException(
            status_code=502,
            detail="Brief analysis failed unexpectedly. Please try again."
        ) from error


# Saved-brief persistence and approved PDF export.
from io import BytesIO
from xml.sax.saxutils import escape
from fastapi import Body, Response
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from app.services.brief_storage import delete_brief, get_brief, list_briefs, save_brief, update_brief


@router.get("")
def get_saved_briefs(limit: int = 50):
    return {"briefs": list_briefs(limit)}


@router.post("", status_code=201)
def create_saved_brief(payload: dict = Body(...)):
    if not isinstance(payload, dict) or not payload.get("original_request"):
        raise HTTPException(status_code=422, detail="A brief with its original request is required.")
    return save_brief(payload)


@router.get("/{brief_id}")
def retrieve_saved_brief(brief_id: str):
    saved = get_brief(brief_id)
    if saved is None:
        raise HTTPException(status_code=404, detail="Saved brief not found.")
    return saved


@router.patch("/{brief_id}")
def edit_saved_brief(brief_id: str, changes: dict = Body(...)):
    saved = update_brief(brief_id, changes)
    if saved is None:
        raise HTTPException(status_code=404, detail="Saved brief not found.")
    return saved


def _pdf_text(value) -> str:
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False, indent=2)
    return escape(str(value if value not in (None, "") else "TBC")).replace("\n", "<br/>")


@router.get("/{brief_id}/export")
def export_saved_brief(brief_id: str):
    saved = get_brief(brief_id)
    if saved is None:
        raise HTTPException(status_code=404, detail="Saved brief not found.")
    if saved.get("review_confirmed") is not True:
        raise HTTPException(
            status_code=409,
            detail="Review and confirm this brief before exporting an approved PDF.",
        )

    buffer = BytesIO()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="BriefTitle", parent=styles["Title"], fontSize=20,
        leading=24, textColor=colors.HexColor("#183b35"), alignment=TA_CENTER,
        spaceAfter=8 * mm,
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading", parent=styles["Heading2"], textColor=colors.HexColor("#176b5b"),
        spaceBefore=5 * mm, spaceAfter=2 * mm,
    ))
    styles.add(ParagraphStyle(name="BodySmall", parent=styles["BodyText"], fontSize=9, leading=13))
    document = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm,
        title="BriefLens Project Brief",
    )
    story = [
        Paragraph("BriefLens · Project Brief", styles["BriefTitle"]),
        Paragraph("Original client request", styles["SectionHeading"]),
        Paragraph(_pdf_text(saved.get("original_request")), styles["BodyText"]),
    ]

    brief = saved.get("brief") or {}
    if isinstance(brief, dict):
        story.append(Paragraph("Editable project brief", styles["SectionHeading"]))
        rows = [[Paragraph("<b>Field</b>", styles["BodySmall"]),
                 Paragraph("<b>Value</b>", styles["BodySmall"])]]
        rows.extend([
            [Paragraph(_pdf_text(key.replace("_", " ").title()), styles["BodySmall"]),
             Paragraph(_pdf_text(value), styles["BodySmall"])]
            for key, value in brief.items()
        ])
        table = Table(rows, colWidths=[48 * mm, 120 * mm], repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8f2ef")),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d5e1dd")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(table)

    for title, key in (
        ("Requirements evidence", "requirements"),
        ("Open decisions", "missing_fields"),
        ("Critical blockers", "critical_blockers"),
        ("Deliverables", "deliverables"),
        ("Client questions", "client_questions"),
        ("Client responses", "client_responses"),
    ):
        items = saved.get(key) or []
        story.append(Paragraph(title, styles["SectionHeading"]))
        if not items:
            story.append(Paragraph("None recorded.", styles["BodySmall"]))
        else:
            entries = items.items() if isinstance(items, dict) else enumerate(items, start=1)
            for label, item in entries:
                if isinstance(item, dict):
                    text = " · ".join(f"{k.replace('_', ' ').title()}: {v}" for k, v in item.items())
                elif key == "client_responses":
                    text = f"Response {label}: {item}"
                else:
                    text = str(item)
                story.append(Paragraph("• " + _pdf_text(text), styles["BodySmall"]))
                story.append(Spacer(1, 2 * mm))

    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph(
        "Human-reviewed export. AI suggestions and user edits should still be confirmed with the client.",
        styles["Italic"],
    ))
    document.build(story)
    filename = f"brief-lens-{brief_id}.pdf"
    return Response(
        content=buffer.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.delete("/{brief_id}", status_code=204)
def remove_saved_brief(brief_id: str):
    if not delete_brief(brief_id):
        raise HTTPException(status_code=404, detail="Saved brief not found.")
    return Response(status_code=204)
