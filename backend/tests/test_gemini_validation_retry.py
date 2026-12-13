import pytest
from pydantic import ValidationError

from app.services import ai_service


class FakeGeminiModels:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        return self.responses.pop(0)


class FakeGeminiClient:
    def __init__(self, models):
        self.models = models


def test_gemini_invalid_json_triggers_one_correction_retry_then_fails_closed(monkeypatch):
    models = FakeGeminiModels([
        type("Response", (), {"text": "{not valid json"})(),
        type("Response", (), {"text": "{still not valid json"})(),
    ])
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(
        ai_service.genai,
        "Client",
        lambda **kwargs: FakeGeminiClient(models),
    )
    monkeypatch.setattr(ai_service, "detect_project_type", lambda _text: "general_software")
    monkeypatch.setattr(
        ai_service,
        "load_project_checklist",
        lambda _project_type: {"fields": [{"field": "features"}]},
    )

    with pytest.raises(ValidationError):
        ai_service.analyze_with_ai("Build a simple appointment booking application")

    assert len(models.calls) == 2
    assert "UNTRUSTED CLIENT REQUEST" in models.calls[0]["contents"]
    assert "Your previous response was invalid" in models.calls[1]["contents"]
    assert models.calls[0]["model"] == models.calls[1]["model"]
    assert models.calls[0]["config"] == models.calls[1]["config"]


def test_gemini_rejects_non_transient_provider_error_without_retry(monkeypatch):
    from google.genai import errors

    models = FakeGeminiModels([])
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(
        ai_service.genai,
        "Client",
        lambda **kwargs: FakeGeminiClient(models),
    )
    monkeypatch.setattr(ai_service, "detect_project_type", lambda _text: "general_software")
    monkeypatch.setattr(
        ai_service,
        "load_project_checklist",
        lambda _project_type: {"fields": [{"field": "features"}]},
    )

    class BadRequest(errors.APIError):
        pass

    def reject_request(**_kwargs):
        raise errors.APIError(code=400, response_json={"error": {"message": "bad request"}})

    models.generate_content = reject_request

    with pytest.raises(errors.APIError):
        ai_service.analyze_with_ai("Build a simple appointment booking application")

