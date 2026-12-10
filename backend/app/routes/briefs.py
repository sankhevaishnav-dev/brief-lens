import re

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import Response
from google.genai import errors

from app.schemas.brief import (
    BriefRequest,
    BriefAnalysisResponse,
    ProjectSaveRequest,
    ProjectUpdateRequest,
    RestoreVersionRequest,
    FollowUpReconciliationRequest,
)
from app.services.ai_service import analyze_with_ai
from app.services import project_store
from app.services.pdf_export import build_project_pdf
from app.rules.contradiction_detection import detect_followup_conflicts

router = APIRouter(prefix="/api/briefs", tags=["Brief Analysis"])

def _storage_call(operation, *args):
    try:
        return operation(*args)
    except Exception as error:
        print(f"Project storage operation failed ({type(error).__name__}); details redacted.")
        raise HTTPException(
            status_code=503,
            detail="Project storage is temporarily unavailable. Please try again shortly.",
            headers={"Retry-After": "15"},
        ) from error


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


@router.post("/reconcile", tags=["Client Follow-up"])
def reconcile_client_reply(request: FollowUpReconciliationRequest):
    conflicts = detect_followup_conflicts(request.original_request, request.client_reply)
    return {
        "conflicts": conflicts,
        "review_required": bool(conflicts),
        "message": (
            "Conflicts were detected. Keep the affected decisions unresolved until the client confirms one option."
            if conflicts else
            "No supported payment-policy or explicit-deadline conflict was detected. This does not prove the reply is conflict-free."
        ),
    }


@router.post("", status_code=201, tags=["Project Storage"])
def save_project(request: ProjectSaveRequest):
    try:
        return project_store.create_project(request.data)
    except Exception as error:
        print(f"Project save failed ({type(error).__name__}); details redacted.")
        raise HTTPException(status_code=503, detail="Project storage is temporarily unavailable.") from error


@router.get("/{project_id}", tags=["Project Storage"])
def retrieve_project(
    project_id: str,
    project_token: str = Header(default="", alias="X-Project-Token"),
):
    project = _storage_call(project_store.get_project, project_id, project_token)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    return project


@router.patch("/{project_id}", tags=["Project Storage"])
def edit_project(
    project_id: str,
    request: ProjectUpdateRequest,
    project_token: str = Header(default="", alias="X-Project-Token"),
):
    project = _storage_call(project_store.update_project, project_id, project_token, request.data)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    return project


@router.get("/{project_id}/versions", tags=["Project Storage"])
def project_versions(
    project_id: str,
    project_token: str = Header(default="", alias="X-Project-Token"),
):
    versions = _storage_call(project_store.list_versions, project_id, project_token)
    if versions is None:
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    return {"versions": versions}


@router.post("/{project_id}/restore", tags=["Project Storage"])
def restore_project_version(
    project_id: str,
    request: RestoreVersionRequest,
    project_token: str = Header(default="", alias="X-Project-Token"),
):
    project = _storage_call(project_store.restore_version, project_id, project_token, request.version)
    if project is None:
        raise HTTPException(status_code=404, detail="Project or requested version not found.")
    return project


@router.get("/{project_id}/export", tags=["Project Export"])
def export_project_pdf(
    project_id: str,
    project_token: str = Header(default="", alias="X-Project-Token"),
):
    project = _storage_call(project_store.get_project, project_id, project_token)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    data = project["data"]
    result = data.get("result", data)
    export_payload = {
        **result,
        "brief": data.get("brief", result.get("brief", {})),
        "briefEdits": data.get("briefEdits", {}),
        "client_responses": result.get("client_responses", []),
    }
    try:
        pdf_bytes = build_project_pdf(export_payload)
    except Exception as error:
        print(f"PDF export failed ({type(error).__name__}); details redacted.")
        raise HTTPException(status_code=500, detail="The PDF export could not be generated.") from error
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="brief-lens-project.pdf"'},
    )


@router.delete("/{project_id}", status_code=204, tags=["Project Storage"])
def remove_project(
    project_id: str,
    project_token: str = Header(default="", alias="X-Project-Token"),
):
    if not _storage_call(project_store.delete_project, project_id, project_token):
        raise HTTPException(status_code=404, detail="Project not found or access token is invalid.")
    return None
