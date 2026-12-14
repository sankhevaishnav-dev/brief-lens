import re
import time

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import Response
from google.genai import errors
from pydantic import ValidationError

from app.schemas.brief import BriefRequest, BriefAnalysisResponse
from app.services.ai_service import analyze_with_ai, load_project_checklist
from app.rules.question_generation import canonical_gap
from app.rules.readiness_score import calculate_readiness_score
from app.rules.project_type import detect_project_type
from app.services import project_store
from app.schemas.brief import ProjectSaveRequest, ProjectUpdateRequest, RestoreVersionRequest, ClientAnswerRequest
from app.services.pdf_export import build_project_pdf

router = APIRouter(
    prefix="/api/briefs",
    tags=["Brief Analysis"]
)

PROJECT_TERMS = re.compile(
    r"\b(website|web site|webpage|web page|web app|application|"
    r"software|app|e-commerce|ecommerce|portfolio|landing page|"
    r"online store|storefront|project|build|create|develop|design|"
    r"feature|deliverable|client|business site|business website|"
    r"mobile app|dashboard|api|platform|booking system|system|tool|automation|automate|workflow)\b",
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
        analysis_started = time.perf_counter()
        result = analyze_with_ai(original_text)
        result["original_request"] = original_text
        print(
            "analysis_timing stage=request_total "
            f"seconds={time.perf_counter() - analysis_started:.3f}"
        )
        return result

    except errors.APIError as error:
        status_code = getattr(error, "code", None)
        provider_status = getattr(error, "status", None)
        # Gemini's APIError message contains provider diagnostics (not the submitted
        # request). Keep it short and redact credential-like values before logging.
        diagnostic = str(getattr(error, "message", "") or "")[:300]
        diagnostic = re.sub(
            r"(?i)(api[_ -]?key|authorization|bearer)\s*[:=]\s*[^\s,;]+",
            r"\1=[redacted]",
            diagnostic,
        )
        diagnostic = re.sub(r"AIza[0-9A-Za-z_-]{20,}", "[redacted]", diagnostic)
        print(
            "Brief analysis provider error "
            f"(type={type(error).__name__}, code={status_code}, "
            f"status={provider_status or 'unknown'}, reason={diagnostic or 'unavailable'})."
        )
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
        if isinstance(error, ValidationError):
            # Log schema locations and error types only; never log submitted input values.
            issues = [
                {
                    "field": ".".join(str(part) for part in item.get("loc", ())),
                    "type": item.get("type", "unknown"),
                }
                for item in error.errors(include_input=False)[:12]
            ]
            print(f"Brief analysis response validation failed: {issues}")
        elif isinstance(error, ValueError):
            # JSON/provider parsing messages are useful for diagnosis; scrub credential-like text.
            diagnostic = str(error)[:200]
            diagnostic = re.sub(
                r"(?i)(api[_ -]?key|authorization|bearer)\s*[:=]\s*[^\s,;]+",
                r"\1=[redacted]",
                diagnostic,
            )
            print(f"Brief analysis failed (ValueError): {diagnostic}")
        else:
            print(f"Brief analysis failed ({type(error).__name__}); exception details redacted.")
        raise HTTPException(
            status_code=502,
            detail="Brief analysis failed unexpectedly. Please try again."
        ) from error


def _storage_call(operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except project_store.ProjectVersionConflict as error:
        raise HTTPException(
            status_code=409,
            detail="This project changed while your answer was being saved. Refresh the project and retry.",
        ) from error
    except Exception as error:
        print(f"Project storage operation failed ({type(error).__name__}); details redacted.")
        raise HTTPException(status_code=503, detail="Project storage is temporarily unavailable. Please try again shortly.", headers={"Retry-After": "15"}) from error


CLIENT_ANSWER_UNCERTAINTY = re.compile(
    r"^(?:maybe|perhaps|possibly|not sure|unsure|i(?:'m| am) not sure|"
    r"i don(?:'t|’t) know|we(?:'ll| will) decide later|"
    r"we(?:'ll| will) confirm later|to be decided|tbd|it depends|"
    r"not decided yet|haven't decided|have not decided)(?:\\b|\\s|[,.;!])",
    re.IGNORECASE,
)


def assess_client_answer(question: str, linked_gap: str, answer: str) -> dict:
    """Conservatively flag explicit uncertainty without rejecting concise answers."""
    cleaned = str(answer or "").strip()
    if not cleaned or CLIENT_ANSWER_UNCERTAINTY.search(cleaned):
        return {
            "status": "needs_clarification",
            "reason": "The reply does not yet provide a confirmed answer. Please provide a specific decision.",
        }
    return {"status": "resolved", "reason": ""}


@router.post("", status_code=201, tags=["Project Storage"])
def save_project(request: ProjectSaveRequest):
    return _storage_call(project_store.create_project, request.data)


@router.get("/{project_id}", tags=["Project Storage"])
def retrieve_project(project_id: str, project_token: str = Header(default="", alias="X-Project-Token")):
    project = _storage_call(project_store.get_project, project_id, project_token)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    return project


@router.patch("/{project_id}", tags=["Project Storage"])
def edit_project(project_id: str, request: ProjectUpdateRequest, project_token: str = Header(default="", alias="X-Project-Token")):
    project = _storage_call(
        project_store.update_project,
        project_id,
        project_token,
        request.data,
        expected_version=request.expected_version,
    )
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    return project


@router.post("/{project_id}/reconcile", tags=["Client Reply Reconciliation"])
def reconcile_client_answer(
    project_id: str,
    request: ClientAnswerRequest,
    project_token: str = Header(default="", alias="X-Project-Token"),
):
    current = _storage_call(project_store.get_project, project_id, project_token)
    if current is None:
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")

    data = current["data"]
    result = data.get("result") if isinstance(data.get("result"), dict) else {}
    missing = result.get("missing_fields") if isinstance(result.get("missing_fields"), list) else []
    linked = canonical_gap(request.linked_gap)
    matching_gap = next(
        (
            item for item in missing
            if isinstance(item, dict)
            and canonical_gap(item.get("field", "")) == linked
        ),
        None,
    )
    if matching_gap is None:
        raise HTTPException(status_code=409, detail="That linked gap is no longer open. Refresh the project before reconciling this answer.")

    brief = data.get("brief") if isinstance(data.get("brief"), dict) else {}
    field_key = next(
        (key for key in brief if canonical_gap(key) == linked),
        None,
    )
    if field_key is None:
        field_key = re.sub(r"[^a-z0-9]+", "_", request.linked_gap.lower()).strip("_")
    before = brief.get(field_key, matching_gap.get("value", "TBC"))
    assessment = assess_client_answer(request.question, request.linked_gap, request.answer)
    resolved = assessment["status"] == "resolved"

    if resolved:
        brief[field_key] = request.answer
        data["brief"] = brief
        # Keep the analysis snapshot and editable brief in sync.
        result["brief"] = brief
        result["missing_fields"] = [
            item for item in missing
            if not (
                isinstance(item, dict)
                and canonical_gap(item.get("field", "")) == linked
            )
        ]
        for question in result.get("client_questions", []):
            if isinstance(question, dict) and canonical_gap(question.get("linked_gap", "")) == linked:
                question["answered"] = True
                question["answer"] = request.answer
                question.pop("latest_pending_answer", None)
                question.pop("clarification_reason", None)
    else:
        # Keep the gap open and the confirmed brief untouched; expose the pending
        # reply separately so a later, specific answer can resolve the same gap.
        data["brief"] = brief
        result["brief"] = brief
        result["missing_fields"] = missing
        for question in result.get("client_questions", []):
            if isinstance(question, dict) and canonical_gap(question.get("linked_gap", "")) == linked:
                question["answered"] = False
                question["latest_pending_answer"] = request.answer
                question["clarification_reason"] = assessment["reason"]

    result["critical_blockers"] = [
        item["field"]
        for item in result["missing_fields"]
        if isinstance(item, dict) and item.get("priority") == "high"
    ]
    original_request = str(result.get("original_request") or data.get("request") or "")
    project_type = result.get("project_type") or detect_project_type(original_request)
    checklist = load_project_checklist(project_type)
    result["readiness_score"] = calculate_readiness_score(
        checklist, result["missing_fields"], original_request,
    )
    data["result"] = result

    responses = data.get("client_responses")
    if not isinstance(responses, list):
        responses = []
    reconciliation = {
        "status": assessment["status"],
        "reason": assessment["reason"],
        "linked_gap": request.linked_gap,
        "question": request.question,
        "answer": request.answer,
        "field": field_key,
        "before": before,
        "after": request.answer if resolved else before,
    }
    responses.append(reconciliation)
    data["client_responses"] = responses
    result["client_responses"] = responses
    data["result"] = result

    updated = _storage_call(
        project_store.update_project,
        project_id,
        project_token,
        data,
        expected_version=current["version"],
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    return {
        **updated,
        "reconciliation": reconciliation,
    }


@router.get("/{project_id}/versions", tags=["Project Storage"])
def project_versions(project_id: str, project_token: str = Header(default="", alias="X-Project-Token")):
    versions = _storage_call(project_store.list_versions, project_id, project_token)
    if versions is None:
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    return {"versions": versions}


@router.post("/{project_id}/restore", tags=["Project Storage"])
def restore_project_version(project_id: str, request: RestoreVersionRequest, project_token: str = Header(default="", alias="X-Project-Token")):
    project = _storage_call(project_store.restore_version, project_id, project_token, request.version)
    if project is None:
        raise HTTPException(status_code=404, detail="Project or requested version not found.")
    return project


@router.get("/{project_id}/export", tags=["Project Export"])
def export_project_pdf(project_id: str, project_token: str = Header(default="", alias="X-Project-Token")):
    project = _storage_call(project_store.get_project, project_id, project_token)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    data = project["data"]
    result = data.get("result", data)
    export_payload = {**result, "brief": data.get("brief", result.get("brief", {})), "briefEdits": data.get("briefEdits", {}), "deliverables": data.get("deliverables", result.get("deliverables", [])), "client_responses": data.get("client_responses", result.get("client_responses", []))}
    try:
        pdf_bytes = build_project_pdf(export_payload)
    except Exception as error:
        print(f"PDF export failed ({type(error).__name__}); details redacted.")
        raise HTTPException(status_code=500, detail="The PDF export could not be generated.") from error
    return Response(content=pdf_bytes, media_type="application/pdf", headers={"Content-Disposition": 'attachment; filename="brief-lens-project.pdf"' })


@router.delete("/{project_id}", status_code=204, tags=["Project Storage"])
def remove_project(project_id: str, project_token: str = Header(default="", alias="X-Project-Token")):
    if not _storage_call(project_store.delete_project, project_id, project_token):
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    return None
