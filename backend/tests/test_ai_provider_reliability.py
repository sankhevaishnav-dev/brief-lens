from types import SimpleNamespace

import pytest
import requests

from app.services import ai_service


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text_payload=None, headers=None):
        self.status_code = status_code
        self._payload = payload
        self._text_payload = text_payload
        self.headers = headers or {}
        self.ok = 200 <= status_code < 300

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload

    def raise_for_status(self):
        if not self.ok:
            error = requests.HTTPError(f"HTTP {self.status_code}")
            error.response = self
            raise error


def test_groq_retries_once_after_rate_limit_and_returns_content(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    sleeps = []
    responses = [
        FakeResponse(
            status_code=429,
            payload={"error": {"message": "rate limited"}},
            headers={"Retry-After": "2"},
        ),
        FakeResponse(
            payload={"choices": [{"message": {"content": "{\"ok\": true}"}}]}
        ),
    ]
    calls = []

    def fake_post(*args, **kwargs):
        calls.append((args, kwargs))
        return responses.pop(0)

    monkeypatch.setattr(ai_service.requests, "post", fake_post)
    monkeypatch.setattr(ai_service.time, "sleep", sleeps.append)

    result = ai_service._generate_with_groq("test prompt")

    assert result.text == '{"ok": true}'
    assert len(calls) == 2
    assert sleeps == [2.0]
    assert calls[0][1]["timeout"] == 30.0
    assert "Bearer test-key" == calls[0][1]["headers"]["Authorization"]


def test_groq_does_not_retry_non_rate_limit_provider_error(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    calls = []

    def fake_post(*args, **kwargs):
        calls.append(kwargs)
        return FakeResponse(
            status_code=401,
            payload={"error": {"code": "invalid_api_key", "message": "denied"}},
        )

    monkeypatch.setattr(ai_service.requests, "post", fake_post)

    with pytest.raises(requests.HTTPError):
        ai_service._generate_with_groq("test prompt")

    assert len(calls) == 1


def test_groq_does_not_retry_when_rate_limit_cooldown_exceeds_budget(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    sleeps = []
    calls = []

    def fake_post(*args, **kwargs):
        calls.append(kwargs)
        return FakeResponse(
            status_code=429,
            payload={"error": {"message": "still rate limited"}},
            headers={"Retry-After": "10"},
        )

    monkeypatch.setattr(ai_service.requests, "post", fake_post)
    monkeypatch.setattr(ai_service.time, "sleep", sleeps.append)

    with pytest.raises(requests.HTTPError):
        ai_service._generate_with_groq("test prompt")

    assert len(calls) == 1
    assert sleeps == []


@pytest.mark.parametrize(
    "payload, message",
    [
        ({"choices": []}, "unexpected response structure"),
        ({"choices": [{"message": {"content": ""}}]}, "empty response"),
        ({"choices": [{"message": {"content": None}}]}, "empty response"),
    ],
)
def test_groq_rejects_empty_or_malformed_chat_completion(payload, message, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setattr(
        ai_service.requests,
        "post",
        lambda *args, **kwargs: FakeResponse(payload=payload),
    )

    with pytest.raises(ValueError, match=message):
        ai_service._generate_with_groq("test prompt")


def test_groq_rejects_non_json_http_success(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setattr(
        ai_service.requests,
        "post",
        lambda *args, **kwargs: FakeResponse(payload=ValueError("not json")),
    )

    with pytest.raises(ValueError, match="unreadable response"):
        ai_service._generate_with_groq("test prompt")


def test_groq_retry_delay_is_bounded_and_uses_retry_after():
    response = SimpleNamespace(headers={"Retry-After": "120"})

    assert ai_service._groq_retry_delay(response) == 35.0


def test_groq_retry_delay_parses_provider_message_when_header_missing():
    response = FakeResponse(
        status_code=429,
        payload={"error": {"message": "Please try again in 3.5 s"}},
    )

    assert ai_service._groq_retry_delay(response) == 4.5


def test_groq_connection_timeout_is_not_retried(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    calls = []

    def fake_post(*args, **kwargs):
        calls.append(kwargs)
        raise requests.Timeout("provider timed out")

    monkeypatch.setattr(ai_service.requests, "post", fake_post)

    with pytest.raises(requests.Timeout):
        ai_service._generate_with_groq("test prompt")

    assert len(calls) == 1
