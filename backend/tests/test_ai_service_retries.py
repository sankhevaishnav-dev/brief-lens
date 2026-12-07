import json
from types import SimpleNamespace

import pytest
from google.genai import errors

from app.services import ai_service


VALID_RESPONSE = json.dumps({
    "original_request": "Build a website for a bakery.",
    "requirements": [],
    "missing_fields": [],
    "critical_blockers": [],
    "deliverables": [],
    "client_questions": [],
    "project_details": {},
    "brief": {},
})


class FakeModels:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0

    def generate_content(self, **kwargs):
        self.calls += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class FakeClient:
    def __init__(self, outcomes):
        self.models = FakeModels(outcomes)


def api_error(error_type, status_code):
    return error_type(
        status_code,
        {
            "error": {
                "code": status_code,
                "message": "temporary test error",
                "status": "RESOURCE_EXHAUSTED" if status_code == 429 else "UNAVAILABLE",
            }
        },
        None,
    )


@pytest.mark.parametrize(
    ("error_type", "status_code"),
    [
        (errors.ClientError, 429),
        (errors.ServerError, 503),
    ],
)
def test_retries_transient_gemini_errors(monkeypatch, error_type, status_code):
    client = FakeClient([
        api_error(error_type, status_code),
        SimpleNamespace(text=VALID_RESPONSE),
    ])
    sleeps = []

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(ai_service.genai, "Client", lambda **kwargs: client)
    monkeypatch.setattr(ai_service, "load_project_checklist", lambda project_type: {"fields": []})
    monkeypatch.setattr(ai_service.time, "sleep", sleeps.append)

    result = ai_service.analyze_with_ai("Build a website for a bakery.")

    assert result["original_request"] == "Build a website for a bakery."
    assert client.models.calls == 2
    assert sleeps == [2]


def test_does_not_retry_non_transient_gemini_errors(monkeypatch):
    client = FakeClient([api_error(errors.ClientError, 400)])
    sleeps = []

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(ai_service.genai, "Client", lambda **kwargs: client)
    monkeypatch.setattr(ai_service, "load_project_checklist", lambda project_type: {"fields": []})
    monkeypatch.setattr(ai_service.time, "sleep", sleeps.append)

    with pytest.raises(errors.ClientError):
        ai_service.analyze_with_ai("Build a website for a bakery.")

    assert client.models.calls == 1
    assert sleeps == []


def test_configures_explicit_gemini_request_timeout(monkeypatch):
    client = FakeClient([SimpleNamespace(text=VALID_RESPONSE)])
    client_kwargs = {}

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(
        ai_service.genai,
        "Client",
        lambda **kwargs: client_kwargs.update(kwargs) or client,
    )
    monkeypatch.setattr(ai_service, "load_project_checklist", lambda project_type: {"fields": []})

    ai_service.analyze_with_ai("Build a website for a bakery.")

    assert client_kwargs["http_options"].timeout == 45000


def test_online_orders_create_payment_and_delivery_gaps_in_full_analysis(monkeypatch):
    client = FakeClient([SimpleNamespace(text=VALID_RESPONSE)])
    checklist = {
        "fields": [
            {"field": "payment_method", "label": "Payment method", "critical": True},
            {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
        ]
    }

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(ai_service.genai, "Client", lambda **kwargs: client)
    monkeypatch.setattr(ai_service, "load_project_checklist", lambda project_type: checklist)

    result = ai_service.analyze_with_ai(
        "Need a website for my bakery, modern look, online orders, by next month."
    )

    missing = {item["field"] for item in result["missing_fields"]}
    questions = {item["linked_gap"] for item in result["client_questions"]}

    assert missing == {"Payment method", "Delivery or pickup options"}
    assert questions == {"Payment method", "Delivery or pickup options"}
