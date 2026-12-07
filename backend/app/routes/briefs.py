import re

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
