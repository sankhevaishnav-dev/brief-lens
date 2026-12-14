"""Request/response contracts for the optional Agentverse conflict reviewer."""
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ConflictReviewRequest(BaseModel):
    original_brief: str = Field(min_length=10, max_length=10000)
    client_reply: str = Field(min_length=2, max_length=10000)
    reviewer_question: str | None = Field(default=None, max_length=300)

    @field_validator("original_brief", "client_reply", "reviewer_question", mode="before")
    @classmethod
    def normalize_text(cls, value):
        if not isinstance(value, str):
            return value
        normalized = value.strip()
        return normalized or None if cls.__name__ == "ConflictReviewRequest" and value == "" else normalized


class ConflictReviewResponse(BaseModel):
    status: Literal["completed"]
    reviewer: str
    report: str = Field(min_length=1)
    human_review_required: bool = True
