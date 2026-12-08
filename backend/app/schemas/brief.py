import json
from typing import Any, Literal
from pydantic import BaseModel, Field, field_validator


class BriefRequest(BaseModel):
    original_request: str = Field(min_length=10, max_length=10000)

    @field_validator("original_request", mode="before")
    @classmethod
    def validate_original_request(cls, value):
        if isinstance(value, str):
            value = value.strip()
        return value


class Requirement(BaseModel):
    text: str
    status: Literal["Confirmed", "Unclear"]
    source_quote: str
    verification_status: Literal["quote_found", "quote_not_found"]
    reason: str = ""


class MissingField(BaseModel):
    field: str
    value: str = "TBC"
    priority: Literal["high", "medium", "low"] = "medium"


class Deliverable(BaseModel):
    item: str
    desc: str


class ClientQuestion(BaseModel):
    question: str
    priority: Literal["high", "medium", "low"]
    linked_gap: str


class BriefAnalysisResponse(BaseModel):
    original_request: str
    project_type: Literal["website", "mobile_app", "general_software", "ecommerce", "restaurant_booking", "fitness_booking", "inventory_management", "dashboard", "api", "portal", "desktop_app"] = "general_software"
    requirements: list[Requirement]
    missing_fields: list[MissingField]
    critical_blockers: list[str]
    deliverables: list[Deliverable]
    client_questions: list[ClientQuestion]
    project_details: dict[str, str]
    brief: dict[str, str]
    readiness_score: dict = Field(default_factory=dict)


class ProjectSaveRequest(BaseModel):
    data: dict[str, Any]

    @field_validator("data")
    @classmethod
    def validate_payload_size(cls, value):
        try:
            serialized = json.dumps(value, ensure_ascii=False)
        except (TypeError, ValueError) as error:
            raise ValueError("Project data must be JSON serializable.") from error
        if len(serialized.encode("utf-8")) > 500_000:
            raise ValueError("Project data must be smaller than 500 KB.")
        return value


class ProjectUpdateRequest(ProjectSaveRequest):
    pass


class RestoreVersionRequest(BaseModel):
    version: int = Field(ge=1)


class FollowUpReconciliationRequest(BaseModel):
    original_request: str = Field(min_length=1, max_length=10000)
    client_reply: str = Field(min_length=1, max_length=10000)


GEMINI_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "project_details": {
            "type": "OBJECT",
            "properties": {
                "page_count": {"type": "STRING"},
                "features": {"type": "STRING"},
                "deadline": {"type": "STRING"},
                "payment_method": {"type": "STRING"},
                "delivery_pickup": {"type": "STRING"},
                "content_owner": {"type": "STRING"},
                "budget": {"type": "STRING"},
                "acceptance_criteria": {"type": "STRING"}
            },
            "required": [
                "page_count", "features", "deadline", "payment_method",
                "delivery_pickup", "content_owner", "budget", "acceptance_criteria"
            ]
        },
        "original_request": {"type": "STRING"},
        "requirements": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "text": {"type": "STRING"},
                    "status": {"type": "STRING", "enum": ["Confirmed", "Unclear"]},
                    "source_quote": {"type": "STRING"},
                    "verification_status": {
                        "type": "STRING", "enum": ["quote_found", "quote_not_found"]
                    },
                    "reason": {"type": "STRING"}
                },
                "required": ["text", "status", "source_quote", "verification_status", "reason"]
            }
        },
        "missing_fields": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "field": {"type": "STRING"},
                    "value": {"type": "STRING"},
                    "priority": {"type": "STRING", "enum": ["high", "medium", "low"]}
                },
                "required": ["field", "value", "priority"]
            }
        },
        "critical_blockers": {"type": "ARRAY", "items": {"type": "STRING"}},
        "deliverables": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "item": {"type": "STRING"},
                    "desc": {"type": "STRING"}
                },
                "required": ["item", "desc"]
            }
        },
        "client_questions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "question": {"type": "STRING"},
                    "priority": {"type": "STRING", "enum": ["high", "medium", "low"]},
                    "linked_gap": {"type": "STRING"}
                },
                "required": ["question", "priority", "linked_gap"]
            }
        },
        "brief": {
            "type": "OBJECT",
            "properties": {},
            "additionalProperties": {"type": "STRING"}
        }
    },
    "required": [
        "original_request", "requirements", "missing_fields", "critical_blockers",
        "deliverables", "client_questions", "project_details", "brief"
    ]
}
