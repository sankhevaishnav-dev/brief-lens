import pytest
from pydantic import ValidationError

from app.services import ai_service


class FakeGeminiModels:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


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

    def reject_request(**_kwargs):
        raise errors.APIError(code=400, response_json={"error": {"message": "bad request"}})

    models.generate_content = reject_request

    with pytest.raises(errors.APIError):
        ai_service.analyze_with_ai("Build a simple appointment booking application")


def test_gemini_transient_outage_uses_configured_fallback_model(monkeypatch):
    from google.genai import errors

    unavailable = errors.APIError(
        code=503,
        response_json={"error": {"message": "temporarily unavailable"}},
    )
    models = FakeGeminiModels([
        unavailable,
        unavailable,
        unavailable,
        type("Response", (), {"text": "{}"})(),
        type("Response", (), {"text": "{}"})(),
    ])
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "primary-test-model")
    monkeypatch.setenv("GEMINI_FALLBACK_MODEL", "fallback-test-model")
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
    monkeypatch.setattr(ai_service.time, "sleep", lambda _seconds: None)

    with pytest.raises(ValidationError):
        ai_service.analyze_with_ai("Build a simple appointment booking application")

    assert [call["model"] for call in models.calls] == [
        "primary-test-model",
        "primary-test-model",
        "primary-test-model",
        "fallback-test-model",
        "primary-test-model",
    ]
    assert "Your previous response was invalid" in models.calls[-1]["contents"]
    assert len({id(call["config"]) for call in models.calls}) == 1
