"""Optional Agentverse-backed client-reply conflict review endpoint."""
from fastapi import APIRouter, HTTPException
from app.schemas.conflict_review import ConflictReviewRequest, ConflictReviewResponse
from app.services.agentverse_conflict_reviewer import (
    AgentverseUnavailable,
    review_conflict,
)

router = APIRouter(prefix="/api/conflict-review", tags=["Conflict Review"])


@router.post("", response_model=ConflictReviewResponse)
async def create_conflict_review(request: ConflictReviewRequest):
    try:
        report = await review_conflict(
            request.original_brief,
            request.client_reply,
            request.reviewer_question,
        )
    except AgentverseUnavailable as error:
        # Do not expose bridge URLs, credentials, or upstream diagnostics.
        raise HTTPException(
            status_code=503,
            detail="The optional conflict reviewer is not currently available.",
            headers={"Retry-After": "30"},
        ) from error

    return ConflictReviewResponse(
        status="completed",
        reviewer="BriefLens Conflict Reviewer v7",
        report=report,
        human_review_required=True,
    )
