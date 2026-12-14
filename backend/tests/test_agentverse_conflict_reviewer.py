import httpx
import pytest

from app.services import agentverse_conflict_reviewer as reviewer


class FakeAsyncClient:
    def __init__(self, *, response=None, error=None, **_kwargs):
        self.response = response
        self.error = error

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_args):
        return False

    async def post(self, *_args, **_kwargs):
        if self.error:
            raise self.error
        return self.response


def configure_bridge(monkeypatch, response=None, error=None):
    monkeypatch.setenv("AGENTVERSE_BRIDGE_URL", "https://bridge.example.test")
    monkeypatch.setenv("AGENTVERSE_BRIDGE_TOKEN", "do-not-log-this-token")
    monkeypatch.setattr(
        reviewer.httpx,
        "AsyncClient",
        lambda **kwargs: FakeAsyncClient(response=response, error=error, **kwargs),
    )


@pytest.mark.asyncio
async def test_review_conflict_returns_trimmed_report(monkeypatch):
    request = httpx.Request("POST", "https://bridge.example.test/v1/conflict-review")
    configure_bridge(
        monkeypatch,
        response=httpx.Response(200, json={"report": "  NO_CONFLICT  "}, request=request),
    )

    result = await reviewer.review_conflict("brief text", "client reply")

    assert result == "NO_CONFLICT"


@pytest.mark.asyncio
async def test_review_conflict_logs_missing_configuration_without_secrets(monkeypatch, caplog):
    monkeypatch.delenv("AGENTVERSE_BRIDGE_URL", raising=False)
    monkeypatch.setenv("AGENTVERSE_BRIDGE_TOKEN", "do-not-log-this-token")

    with pytest.raises(reviewer.AgentverseUnavailable):
        await reviewer.review_conflict("private brief", "private reply")

    assert "missing_configuration" in caplog.text
    assert "do-not-log-this-token" not in caplog.text
    assert "private brief" not in caplog.text


@pytest.mark.asyncio
async def test_review_conflict_logs_upstream_status(monkeypatch, caplog):
    request = httpx.Request("POST", "https://bridge.example.test/v1/conflict-review")
    configure_bridge(monkeypatch, response=httpx.Response(503, request=request))

    with pytest.raises(reviewer.AgentverseUnavailable):
        await reviewer.review_conflict("private brief", "private reply")

    assert "upstream_http_error" in caplog.text
    assert "upstream_status=503" in caplog.text
    assert "do-not-log-this-token" not in caplog.text
    assert "private brief" not in caplog.text


@pytest.mark.asyncio
async def test_review_conflict_logs_timeout(monkeypatch, caplog):
    configure_bridge(
        monkeypatch,
        error=httpx.ReadTimeout("sensitive request detail"),
    )

    with pytest.raises(reviewer.AgentverseUnavailable):
        await reviewer.review_conflict("private brief", "private reply")

    assert "category=timeout" in caplog.text
    assert "private brief" not in caplog.text


@pytest.mark.asyncio
async def test_review_conflict_rejects_invalid_json_and_payload(monkeypatch, caplog):
    request = httpx.Request("POST", "https://bridge.example.test/v1/conflict-review")
    invalid_json = httpx.Response(200, content=b"not-json", request=request)
    configure_bridge(monkeypatch, response=invalid_json)

    with pytest.raises(reviewer.AgentverseUnavailable):
        await reviewer.review_conflict("brief", "reply")
    assert "category=invalid_json" in caplog.text

    caplog.clear()
    invalid_payload = httpx.Response(200, json={"report": "  "}, request=request)
    configure_bridge(monkeypatch, response=invalid_payload)

    with pytest.raises(reviewer.AgentverseUnavailable):
        await reviewer.review_conflict("brief", "reply")
    assert "category=invalid_payload" in caplog.text
