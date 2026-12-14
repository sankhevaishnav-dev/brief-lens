from fastapi.testclient import TestClient
from app.main import app
from app.routes import conflict_review as route_module


client = TestClient(app)


def test_conflict_review_returns_report_and_human_review_flag(monkeypatch):
    async def fake_review(original_brief, client_reply, reviewer_question=None):
        assert "five-page" in original_brief
        assert "three-page" in client_reply
        return "OVERALL RESULT: NEEDS_CLARIFICATION"

    monkeypatch.setattr(route_module, "review_conflict", fake_review)
    response = client.post(
        "/api/conflict-review",
        json={
            "original_brief": "Build a five-page bakery website.",
            "client_reply": "Please make it a three-page website.",
        },
    )
    assert response.status_code == 200
    assert response.json()["status"] == "completed"
    assert response.json()["human_review_required"] is True
    assert "NEEDS_CLARIFICATION" in response.json()["report"]


def test_conflict_review_fails_closed_when_bridge_is_unavailable(monkeypatch):
    async def unavailable(*args, **kwargs):
        from app.services.agentverse_conflict_reviewer import AgentverseUnavailable
        raise AgentverseUnavailable("not configured")

    monkeypatch.setattr(route_module, "review_conflict", unavailable)
    response = client.post(
        "/api/conflict-review",
        json={
            "original_brief": "Build a five-page bakery website.",
            "client_reply": "Please make it a three-page website.",
        },
    )
    assert response.status_code == 503
    assert "not currently available" in response.json()["detail"]


def test_conflict_review_rejects_whitespace_only_required_fields():
    response = client.post(
        "/api/conflict-review",
        json={
            "original_brief": "          ",
            "client_reply": "   ",
        },
    )
    assert response.status_code == 422


def test_conflict_review_normalizes_optional_question():
    async def fake_review(original_brief, client_reply, reviewer_question=None):
        assert reviewer_question is None
        return "OVERALL RESULT: NO_CONFLICT"

    monkeypatch = __import__("pytest").MonkeyPatch()
    monkeypatch.setattr(route_module, "review_conflict", fake_review)
    try:
        response = client.post(
            "/api/conflict-review",
            json={
                "original_brief": "Build a five-page bakery website.",
                "client_reply": "Keep the same five-page website.",
                "reviewer_question": "   ",
            },
        )
    finally:
        monkeypatch.undo()
    assert response.status_code == 200
