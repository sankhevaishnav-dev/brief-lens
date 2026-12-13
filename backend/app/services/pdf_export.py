"""Accessible, evidence-oriented PDF export for a saved BriefLens project."""
from html import escape
from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether, HRFlowable,
)


def _p(value: Any, style: ParagraphStyle) -> Paragraph:
    text = escape(str(value if value not in (None, "") else "TBC")).replace("\n", "<br/>")
    return Paragraph(text, style)


def build_project_pdf(payload: dict[str, Any]) -> bytes:
    """Return a PDF byte string without writing user content to disk."""
    output = BytesIO()
    document = SimpleDocTemplate(
        output, pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title="BriefLens Project Brief", author="BriefLens",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="BriefLensTitle", parent=styles["Title"], alignment=TA_CENTER,
        textColor=colors.HexColor("#183b36"), spaceAfter=5 * mm,
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading", parent=styles["Heading2"],
        textColor=colors.HexColor("#183b36"), spaceBefore=5 * mm, spaceAfter=2 * mm,
    ))
    styles.add(ParagraphStyle(
        name="SmallBody", parent=styles["BodyText"], fontSize=8.5, leading=11,
    ))
    body = styles["BodyText"]
    small = styles["SmallBody"]
    story = [
        Paragraph("BriefLens", styles["BriefLensTitle"]),
        Paragraph("Evidence-backed project brief", styles["Heading2"]),
        Spacer(1, 3 * mm),
    ]

    def heading(text: str) -> None:
        story.append(Paragraph(escape(text), styles["SectionHeading"]))

    heading("Original client request")
    story.append(_p(payload.get("original_request"), body))

    heading("Review confirmation")
    review_status = (
        "Confirmed by user" if payload.get("reviewConfirmed") is True else "Not confirmed"
    )
    story.append(_p(f"Review status: {review_status}", body))
    story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#d8e2df")))

    heading("Requirements and source evidence")
    for item in payload.get("requirements", []):
        status = escape(str(item.get("status", "Unclear")))
        quote = item.get("source_quote") or "No source quote provided"
        parts = [
            Paragraph(f"<b>{status}:</b> {escape(str(item.get('text', '')))}", body),
            _p(f"Source: {quote}", small),
        ]
        if item.get("reason"):
            parts.append(_p(f"Review note: {item['reason']}", small))
        story.append(KeepTogether(parts))
        story.append(Spacer(1, 2 * mm))

    heading("Open decisions")
    fields = payload.get("missing_fields", [])
    if fields:
        rows = [[_p("Decision", small), _p("Current value", small), _p("Priority / status", small)]]
        for item in fields:
            status = item.get("resolution_status", "open")
            value = item.get("client_answer") if status == "resolved" else item.get("value", "TBC")
            rows.append([
                _p(item.get("field"), small), _p(value, small),
                _p(f"{item.get('priority', 'medium')} / {status}", small),
            ])
        table = Table(rows, colWidths=[58 * mm, 75 * mm, 40 * mm], repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eaf1ef")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d5dfdc")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(table)
    else:
        story.append(_p("No open checklist fields were identified.", body))

    blockers = payload.get("critical_blockers", [])
    if blockers:
        heading("Critical blockers")
        for blocker in blockers:
            story.append(_p(f"• {blocker}", body))

    heading("Deliverables")
    for item in payload.get("deliverables", []):
        story.append(_p(f"• {item.get('item', 'Deliverable')}: {item.get('desc', '')}", body))

    heading("Prioritised client questions")
    for item in payload.get("client_questions", []):
        story.append(_p(
            f"• [{item.get('priority', 'medium')}] {item.get('question', '')} "
            f"(linked gap: {item.get('linked_gap', 'TBC')})", body
        ))

    heading("Editable brief")
    brief = payload.get("brief", {})
    for key, value in brief.items():
        story.append(_p(f"{str(key).replace('_', ' ').title()}: {value}", body))
        if payload.get("briefEdits", {}).get(key):
            story.append(_p("User-edited; not verified against the original request.", small))

    responses = payload.get("client_responses", [])
    if responses:
        heading("Client follow-up answers")
        story.append(_p(
            "These answers were entered after the original request and are not original-request source quotes.",
            small,
        ))
        for response in responses:
            # Current reconciliation records are flat objects. Also accept the
            # earlier grouped {answers: [...]} representation for old projects.
            answers = response.get("answers")
            if not isinstance(answers, list):
                answers = [response]
            for answer in answers:
                if not isinstance(answer, dict):
                    continue
                field = answer.get("field") or answer.get("linked_gap") or "Client answer"
                answer_text = answer.get("answer") or "TBC"
                status = answer.get("status", "recorded")
                story.append(_p(
                    f"• {field}: {answer_text} ({status}; client follow-up)", body
                ))

    score = payload.get("readiness_score", {})
    if score:
        heading("Readiness")
        story.append(_p(
            f"{score.get('score', 0)}% — {score.get('resolved_fields', 0)} of "
            f"{score.get('total_fields', 0)} applicable fields resolved. "
            "This measures information completeness, not project success.", small
        ))

    story.append(Spacer(1, 6 * mm))
    story.append(_p(
        "Human review required: matching source wording does not guarantee correct interpretation. "
        "Confirm scope and obtain client agreement separately.", small
    ))
    document.build(story)
    return output.getvalue()
