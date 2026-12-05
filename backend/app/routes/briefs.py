
from fastapi import APIRouter, HTTPException

from app.schemas.brief import (
    BriefRequest,
    BriefAnalysisResponse
)
from app.services.ai_service import analyze_with_ai
from app.validator.quote_verifier import verify_requirement_quotes

router = APIRouter(
    prefix="/api/briefs",
    tags=["Brief Analysis"]
)


@router.post("/analyze", response_model=BriefAnalysisResponse)
def analyze_brief(request: BriefRequest):
    original_text = request.original_request.strip()

    try:
        # Get analysis from Gemini
        result = analyze_with_ai(original_text)

        # Verify every source quote against the original request
        result["requirements"] = verify_requirement_quotes(
            original_text,
            result.get("requirements", [])
        ) 

        # Always preserve the exact original request
        result["original_request"] = original_text

        return result

    except Exception as error:
        print(f"Brief analysis error: {type(error).__name__}: {error}")

        raise HTTPException(
            status_code=502,
            detail="Brief analysis failed. Please try again."
        )
