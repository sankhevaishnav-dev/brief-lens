import re

from fastapi import APIRouter, HTTPException

from app.schemas.brief import BriefRequest, BriefAnalysisResponse
from app.services.ai_service import analyze_with_ai
from app.validator.quote_verifier import verify_requirement_quotes

router = APIRouter(
    prefix="/api/briefs",
    tags=["Brief Analysis"]
)

PROJECT_TERMS = re.compile(
    r"\\b(website|web site|webpage|web page|web app|application|"
    r"software|app|e-commerce| ecommerce|portfolio|landing page|"
    r"online store|storefront|project|build|create|develop|design|"
    r"feature|deliverable|client|business site|business website|"
    r"mobile app|dashboard|api|platform|booking system)\\b",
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

        result["requirements"] = verify_requirement_quotes(
            original_text,
            result.get("requirements", [])
        )
        result["original_request"] = original_text
        return result

    except Exception as error:
        print(f"Brief analysis error: {type(error).__name__}: {error}")
        raise HTTPException(
            status_code=502,
            detail="Brief analysis failed. Please try again."
        )
