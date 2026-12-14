import pytest
from fastapi.testclient import TestClient

from app.routes import briefs as brief_routes

from app.main import app


def test_project_api_lifecycle_and_pdf_export(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "routes.sqlite3"))
    client = TestClient(app)

    original = {
        "request": "Need a website for a bakery",
        "result": {
            "original_request": "Need a website for a bakery",
            "requirements": [
                {
                    "text": "A website",
                    "status": "Confirmed",
                    "verification_status": "quote_found",
                    "source_quote": "website",
                    "reason": "",
                }
            ],
            "missing_fields": [
                {"field": "Page count", "value": "TBC", "priority": "high"}
            ],
            "critical_blockers": [],
            "deliverables": [{"item": "Website", "desc": "Bakery website"}],
            "client_questions": [],
            "readiness_score": {"score": 25, "resolved_fields": 1, "total_fields": 4},
        },
        "brief": {"project_name": "Bakery website"},
        "briefEdits": {},
        "deliverables": [{"item": "Website", "desc": "Bakery website", "done": False}],
        "clientReply": "",
        "clientAnswers": {},
    }

    saved_response = client.post("/api/briefs", json={"data": original})
    assert saved_response.status_code == 201
    saved = saved_response.json()
    project_id = saved["id"]
    token = saved["access_token"]
    headers = {"X-Project-Token": token}

    unauthorized = client.get(f"/api/briefs/{project_id}")
    assert unauthorized.status_code == 404

    retrieved_response = client.get(f"/api/briefs/{project_id}", headers=headers)
    assert retrieved_response.status_code == 200
    assert retrieved_response.json()["data"] == original
    assert "access_token" not in retrieved_response.json()

    updated = {**original, "brief": {"project_name": "Updated bakery website"}}
    update_response = client.patch(
        f"/api/briefs/{project_id}", json={"data": updated}, headers=headers
    )
    assert update_response.status_code == 200
    assert update_response.json()["version"] == 2

    versions_response = client.get(f"/api/briefs/{project_id}/versions", headers=headers)
    assert versions_response.status_code == 200
    assert [item["version"] for item in versions_response.json()["versions"]] == [2, 1]

    restore_response = client.post(
        f"/api/briefs/{project_id}/restore",
        json={"version": 1},
        headers=headers,
    )
    assert restore_response.status_code == 200
    assert restore_response.json()["version"] == 3
    assert restore_response.json()["data"]["brief"]["project_name"] == "Bakery website"

    pdf_response = client.get(f"/api/briefs/{project_id}/export", headers=headers)
    assert pdf_response.status_code == 200
    assert pdf_response.headers["content-type"] == "application/pdf"
    assert pdf_response.content.startswith(b"%PDF")

    delete_response = client.delete(f"/api/briefs/{project_id}", headers=headers)
    assert delete_response.status_code == 204
    assert client.get(f"/api/briefs/{project_id}", headers=headers).status_code == 404


def test_client_answer_reconciles_only_linked_gap_and_creates_version(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "reconcile.sqlite3"))
    client = TestClient(app)
    original = {
        "request": "Need a website for a bakery",
        "result": {
            "original_request": "Need a website for a bakery",
            "missing_fields": [
                {"field": "Page count", "value": "TBC", "priority": "high"},
                {"field": "Budget", "value": "TBC", "priority": "medium"},
            ],
            "client_questions": [
                {"question": "How many pages?", "priority": "high", "linked_gap": "Page count"},
                {"question": "What is the budget?", "priority": "medium", "linked_gap": "Budget"},
            ],
        },
        "brief": {"project_name": "Bakery website", "page_count": "TBC", "budget": "TBC"},
        "briefEdits": {},
        "deliverables": [],
    }
    saved = client.post("/api/briefs", json={"data": original}).json()
    project_id = saved["id"]
    headers = {"X-Project-Token": saved["access_token"]}

    response = client.post(
        f"/api/briefs/{project_id}/reconcile",
        headers=headers,
        json={
            "linked_gap": "Page count",
            "question": "How many pages?",
            "answer": "Five pages",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["version"] == 2
    assert payload["reconciliation"] == {
        "linked_gap": "Page count",
        "question": "How many pages?",
        "answer": "Five pages",
        "field": "page_count",
        "before": "TBC",
        "after": "Five pages",
        "status": "resolved",
        "reason": "",
    }
    assert payload["data"]["brief"] == {
        "project_name": "Bakery website",
        "page_count": "Five pages",
        "budget": "TBC",
    }
    assert payload["data"]["result"]["brief"] == payload["data"]["brief"]
    assert payload["data"]["result"]["brief"]["page_count"] == "Five pages"
    assert [item["field"] for item in payload["data"]["result"]["missing_fields"]] == ["Budget"]
    assert payload["data"]["result"]["critical_blockers"] == []
    readiness = payload["data"]["result"]["readiness_score"]
    assert readiness["score"] is not None
    assert "Project budget" in readiness["unresolved_fields"]
    assert not any("page" in field.casefold() for field in readiness["unresolved_fields"])
    assert readiness["resolved_fields"] == readiness["total_fields"] - len(readiness["unresolved_fields"])
    assert payload["data"]["result"]["client_questions"][0]["answered"] is True
    assert payload["data"]["result"]["client_questions"][1].get("answered") is not True
    assert len(payload["data"]["client_responses"]) == 1
    assert payload["data"]["result"]["client_responses"][0]["answer"] == "Five pages"

    versions = client.get(f"/api/briefs/{project_id}/versions", headers=headers).json()["versions"]
    assert [item["version"] for item in versions] == [2, 1]
    assert versions[1]["data"]["brief"]["page_count"] == "TBC"

    unauthorized = client.post(
        f"/api/briefs/{project_id}/reconcile",
        json={"linked_gap": "Budget", "question": "Budget?", "answer": "$500"},
    )
    assert unauthorized.status_code == 404



@pytest.mark.parametrize("answer", ["Not sure yet", "We'll decide later", "Maybe five"])
def test_uncertain_client_answer_stays_pending_without_overwriting_brief(tmp_path, monkeypatch, answer):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "pending-reconcile.sqlite3"))
    client = TestClient(app)
    original = {
        "request": "Need a website for a bakery",
        "result": {
            "original_request": "Need a website for a bakery",
            "missing_fields": [{"field": "Page count", "value": "TBC", "priority": "high"}],
            "client_questions": [{"question": "How many pages?", "priority": "high", "linked_gap": "Page count"}],
        },
        "brief": {"page_count": "Existing confirmed value"},
    }
    saved = client.post("/api/briefs", json={"data": original}).json()
    headers = {"X-Project-Token": saved["access_token"]}
    response = client.post(
        f"/api/briefs/{saved['id']}/reconcile", headers=headers,
        json={"linked_gap": "Page count", "question": "How many pages?", "answer": answer},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["reconciliation"]["status"] == "needs_clarification"
    assert payload["data"]["brief"]["page_count"] == "Existing confirmed value"
    assert payload["data"]["result"]["brief"]["page_count"] == "Existing confirmed value"
    assert payload["data"]["result"]["missing_fields"] == original["result"]["missing_fields"]
    question = payload["data"]["result"]["client_questions"][0]
    assert question.get("answered") is not True
    assert question["latest_pending_answer"] == answer
    assert payload["data"]["client_responses"][-1]["status"] == "needs_clarification"
    assert payload["version"] == 2


def test_pending_client_reply_can_later_be_resolved_and_history_is_preserved(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "pending-then-resolved.sqlite3"))
    client = TestClient(app)
    original = {
        "request": "Need a website for a bakery",
        "result": {
            "original_request": "Need a website for a bakery",
            "missing_fields": [{"field": "Page count", "value": "TBC", "priority": "high"}],
            "client_questions": [{"question": "How many pages?", "priority": "high", "linked_gap": "Page count"}],
        },
        "brief": {"page_count": "TBC"},
    }
    saved = client.post("/api/briefs", json={"data": original}).json()
    headers = {"X-Project-Token": saved["access_token"]}
    base = f"/api/briefs/{saved['id']}/reconcile"
    pending = client.post(base, headers=headers, json={
        "linked_gap": "Page count", "question": "How many pages?", "answer": "Maybe five",
    })
    assert pending.status_code == 200
    resolved = client.post(base, headers=headers, json={
        "linked_gap": "Page count", "question": "How many pages?", "answer": "5 pages",
    })
    assert resolved.status_code == 200
    payload = resolved.json()
    assert payload["reconciliation"]["status"] == "resolved"
    assert payload["data"]["brief"]["page_count"] == "5 pages"
    assert payload["data"]["result"]["missing_fields"] == []
    assert payload["data"]["result"]["client_questions"][0]["answered"] is True
    assert [item["status"] for item in payload["data"]["client_responses"]] == [
        "needs_clarification", "resolved"
    ]

def test_concurrent_client_replies_do_not_overwrite_each_other(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "concurrent-reconcile.sqlite3"))
    client = TestClient(app)
    original = {
        "request": "Need a website for a bakery",
        "result": {
            "original_request": "Need a website for a bakery",
            "missing_fields": [
                {"field": "Page count", "value": "TBC", "priority": "high"},
                {"field": "Budget", "value": "TBC", "priority": "medium"},
            ],
            "client_questions": [
                {"question": "How many pages?", "priority": "high", "linked_gap": "Page count"},
                {"question": "What is the budget?", "priority": "medium", "linked_gap": "Budget"},
            ],
        },
        "brief": {"page_count": "TBC", "budget": "TBC"},
    }
    saved = client.post("/api/briefs", json={"data": original}).json()
    project_id = saved["id"]
    headers = {"X-Project-Token": saved["access_token"]}

    original_get = brief_routes.project_store.get_project
    both_read_snapshot = Barrier(2)

    def synchronized_get(project, token):
        snapshot = original_get(project, token)
        if project == project_id:
            both_read_snapshot.wait(timeout=5)
        return snapshot

    monkeypatch.setattr(brief_routes.project_store, "get_project", synchronized_get)

    def reply(linked_gap, question, answer):
        return client.post(
            f"/api/briefs/{project_id}/reconcile",
            headers=headers,
            json={"linked_gap": linked_gap, "question": question, "answer": answer},
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        page_reply = executor.submit(reply, "Page count", "How many pages?", "Five pages")
        budget_reply = executor.submit(reply, "Budget", "What is the budget?", "$5,000")
        responses = [page_reply.result(timeout=10), budget_reply.result(timeout=10)]

    assert sorted(response.status_code for response in responses) == [200, 409]
    latest = original_get(project_id, saved["access_token"])
    brief = latest["data"]["brief"]
    assert sum((brief["page_count"] != "TBC", brief["budget"] != "TBC")) == 1
    assert latest["version"] == 2
    assert len(latest["data"]["client_responses"]) == 1
    assert len(latest["data"]["result"]["missing_fields"]) == 1


def test_client_answer_rejects_gap_that_is_not_open(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "closed-gap.sqlite3"))
    client = TestClient(app)
    saved = client.post(
        "/api/briefs",
        json={"data": {"result": {"missing_fields": []}, "brief": {"budget": "TBC"}}},
    ).json()
    response = client.post(
        f"/api/briefs/{saved['id']}/reconcile",
        headers={"X-Project-Token": saved["access_token"]},
        json={"linked_gap": "Budget", "question": "Budget?", "answer": "$500"},
    )
    assert response.status_code == 409


@pytest.mark.parametrize(
    ("operation", "method", "path", "payload"),
    [
        ("get_project", "get", "/api/briefs/project-id", None),
        ("update_project", "patch", "/api/briefs/project-id", {"data": {}}),
        ("list_versions", "get", "/api/briefs/project-id/versions", None),
        ("restore_version", "post", "/api/briefs/project-id/restore", {"version": 1}),
        ("get_project", "get", "/api/briefs/project-id/export", None),
        ("delete_project", "delete", "/api/briefs/project-id", None),
    ],
)
def test_storage_outage_returns_retryable_service_error(
    monkeypatch, operation, method, path, payload
):
    def unavailable(*_args, **_kwargs):
        raise RuntimeError("database connection details must not leak")

    monkeypatch.setattr(brief_routes.project_store, operation, unavailable)
    client = TestClient(app)
    request_kwargs = {"headers": {"X-Project-Token": "test-token"}}
    if payload is not None:
        request_kwargs["json"] = payload
    response = client.request(method.upper(), path, **request_kwargs)
    assert response.status_code == 503
    assert response.headers["retry-after"] == "15"
    assert response.json()["detail"] == (
        "Project storage is temporarily unavailable. Please try again shortly."
    )
    assert "database connection details" not in response.text



def test_pdf_export_uses_latest_saved_edits_and_deliverable_state(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "pdf-current-state.sqlite3"))
    captured = {}

    def capture_pdf(payload):
        captured.update(payload)
        return b"%PDF-test"

    monkeypatch.setattr(brief_routes, "build_project_pdf", capture_pdf)
    client = TestClient(app)
    original = {
        "request": "Need a website for a bakery",
        "result": {"original_request": "Need a website for a bakery", "requirements": []},
        "brief": {"project_name": "Bakery website"},
        "briefEdits": {},
        "deliverables": [{"item": "Website", "desc": "Initial scope", "done": False}],
    }
    saved = client.post("/api/briefs", json={"data": original}).json()
    headers = {"X-Project-Token": saved["access_token"]}
    latest = {
        **original,
        "brief": {"project_name": "Updated bakery website"},
        "briefEdits": {"project_name": True},
        "deliverables": [{"item": "Website", "desc": "Updated scope", "done": True}],
    }
    update = client.patch(
        f"/api/briefs/{saved['id']}", json={"data": latest}, headers=headers
    )
    assert update.status_code == 200

    response = client.get(f"/api/briefs/{saved['id']}/export", headers=headers)
    assert response.status_code == 200
    assert response.content == b"%PDF-test"
    assert captured["brief"] == {"project_name": "Updated bakery website"}
    assert captured["briefEdits"] == {"project_name": True}
    assert captured["deliverables"] == [
        {"item": "Website", "desc": "Updated scope", "done": True}
    ]



def test_project_access_token_is_never_returned_after_creation(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "token-privacy.sqlite3"))
    client = TestClient(app)
    created = client.post(
        "/api/briefs",
        json={"data": {"request": "Private project", "brief": {"scope": "TBC"}}},
    )
    assert created.status_code == 201
    payload = created.json()
    token = payload["access_token"]
    project_id = payload["id"]
    headers = {"X-Project-Token": token}

    retrieved = client.get(f"/api/briefs/{project_id}", headers=headers)
    assert retrieved.status_code == 200
    assert "access_token" not in retrieved.json()
    assert token not in retrieved.text

    updated = client.patch(
        f"/api/briefs/{project_id}",
        headers=headers,
        json={"data": {"request": "Private project", "brief": {"scope": "Updated"}}},
    )
    assert updated.status_code == 200
    assert "access_token" not in updated.json()
    assert token not in updated.text

    history = client.get(f"/api/briefs/{project_id}/versions", headers=headers)
    assert history.status_code == 200
    assert token not in history.text
    assert all("access_token" not in version for version in history.json()["versions"])

    exported = client.get(f"/api/briefs/{project_id}/export", headers=headers)
    assert exported.status_code == 200
    assert token.encode("utf-8") not in exported.content



def test_project_update_rejects_stale_expected_version(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "stale-project-update.sqlite3"))
    client = TestClient(app)
    original = {"request": "Need a website for a bakery", "brief": {"project_name": "Bakery"}}
    saved = client.post("/api/briefs", json={"data": original}).json()
    headers = {"X-Project-Token": saved["access_token"]}
    project_id = saved["id"]

    first_update = {
        "data": {**original, "brief": {"project_name": "Bakery with online ordering"}},
        "expected_version": 1,
    }
    first = client.patch(f"/api/briefs/{project_id}", json=first_update, headers=headers)
    assert first.status_code == 200
    assert first.json()["version"] == 2

    stale_update = {
        "data": {**original, "brief": {"project_name": "Bakery with booking"}},
        "expected_version": 1,
    }
    stale = client.patch(f"/api/briefs/{project_id}", json=stale_update, headers=headers)
    assert stale.status_code == 409
    assert "changed while your answer was being saved" in stale.json()["detail"]

    latest = client.get(f"/api/briefs/{project_id}", headers=headers).json()
    assert latest["version"] == 2
    assert latest["data"]["brief"]["project_name"] == "Bakery with online ordering"


def test_restore_rejects_intervening_edit_instead_of_overwriting_it(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "concurrent-restore.sqlite3"))
    client = TestClient(app)
    original = {"request": "Need a website for a bakery", "brief": {"project_name": "Bakery"}}
    saved = client.post("/api/briefs", json={"data": original}).json()
    project_id = saved["id"]
    headers = {"X-Project-Token": saved["access_token"]}
    newer = {**original, "brief": {"project_name": "Bakery with online ordering"}}
    updated = client.patch(
        f"/api/briefs/{project_id}",
        json={"data": newer, "expected_version": 1},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["version"] == 2

    original_update = brief_routes.project_store.update_project

    def racing_update(project, token, payload, expected_version=None):
        # Simulate a second editor committing after restore reads its snapshot.
        intervening = {**newer, "brief": {"project_name": "Newest editor change"}}
        committed = original_update(
            project, token, intervening, expected_version=expected_version
        )
        assert committed["version"] == 3
        # The restore's original expected version is now stale and must fail.
        return original_update(
            project, token, payload, expected_version=expected_version
        )

    monkeypatch.setattr(brief_routes.project_store, "update_project", racing_update)
    restored = client.post(
        f"/api/briefs/{project_id}/restore",
        json={"version": 1},
        headers=headers,
    )
    assert restored.status_code == 409
    latest = client.get(f"/api/briefs/{project_id}", headers=headers).json()
    assert latest["version"] == 3
    assert latest["data"]["brief"]["project_name"] == "Newest editor change"


def test_project_token_cannot_access_another_projects_data_or_actions(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "project-isolation.sqlite3"))
    client = TestClient(app)

    first = client.post(
        "/api/briefs",
        json={"data": {"request": "First private project", "brief": {"name": "First"}}},
    ).json()
    second = client.post(
        "/api/briefs",
        json={
            "data": {
                "request": "Second private project",
                "result": {"missing_fields": [{"field": "Budget", "value": "TBC"}]},
                "brief": {"name": "Second", "budget": "TBC"},
            }
        },
    ).json()
    project_id = second["id"]
    wrong_headers = {"X-Project-Token": first["access_token"]}

    requests = [
        ("get", f"/api/briefs/{project_id}", None),
        ("patch", f"/api/briefs/{project_id}", {"data": {"brief": {"name": "Tampered"}}}),
        ("get", f"/api/briefs/{project_id}/versions", None),
        ("post", f"/api/briefs/{project_id}/restore", {"version": 1}),
        ("post", f"/api/briefs/{project_id}/reconcile", {
            "linked_gap": "Budget", "question": "Budget?", "answer": "$500"
        }),
        ("get", f"/api/briefs/{project_id}/export", None),
        ("delete", f"/api/briefs/{project_id}", None),
    ]
    for method, url, payload in requests:
        kwargs = {"headers": wrong_headers}
        if payload is not None:
            kwargs["json"] = payload
        response = client.request(method.upper(), url, **kwargs)
        assert response.status_code == 404, (method, url, response.text)

    correct_headers = {"X-Project-Token": second["access_token"]}
    unchanged = client.get(f"/api/briefs/{project_id}", headers=correct_headers)
    assert unchanged.status_code == 200
    assert unchanged.json()["data"]["brief"] == {"name": "Second", "budget": "TBC"}
    assert unchanged.json()["version"] == 1


def test_project_creation_storage_outage_is_retryable_and_redacted(monkeypatch):
    def unavailable(*_args, **_kwargs):
        raise RuntimeError("database password and connection details must not leak")

    monkeypatch.setattr(brief_routes.project_store, "create_project", unavailable)
    client = TestClient(app)
    response = client.post("/api/briefs", json={"data": {"request": "A website"}})

    assert response.status_code == 503
    assert response.headers["retry-after"] == "15"
    assert response.json()["detail"] == (
        "Project storage is temporarily unavailable. Please try again shortly."
    )
    assert "database password" not in response.text
    assert "connection details" not in response.text


def test_analysis_network_timeout_returns_safe_retryable_error_and_preserves_request(monkeypatch):
    import requests

    original_request = "Build a bakery website with online ordering"

    def provider_timeout(_text):
        raise requests.Timeout("upstream connection timed out; private provider details")

    monkeypatch.setattr(brief_routes, "analyze_with_ai", provider_timeout)
    client = TestClient(app)
    response = client.post(
        "/api/briefs/analyze",
        json={"original_request": original_request},
    )

    # The request remains with the caller; the API does not return a false analysis.
    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Brief analysis failed unexpectedly. Please try again."
    )
    assert "private provider details" not in response.text
    assert original_request not in response.text


def test_malformed_provider_json_fails_closed_without_partial_brief(monkeypatch):
    def malformed_provider_response(_text):
        raise ValueError("provider returned malformed JSON with internal diagnostics")

    monkeypatch.setattr(brief_routes, "analyze_with_ai", malformed_provider_response)
    client = TestClient(app)
    response = client.post(
        "/api/briefs/analyze",
        json={"original_request": "Build a mobile app for booking appointments"},
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Brief analysis failed unexpectedly. Please try again."
    )
    assert "requirements" not in response.json()
    assert "internal diagnostics" not in response.text



def test_pdf_rendering_failure_returns_safe_server_error(monkeypatch, tmp_path):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "pdf-failure.sqlite3"))

    def broken_renderer(_payload):
        raise RuntimeError("private filesystem path and document contents")

    monkeypatch.setattr(brief_routes, "build_project_pdf", broken_renderer)
    client = TestClient(app)
    saved = client.post(
        "/api/briefs",
        json={"data": {"request": "Build a bakery website", "brief": {"scope": "Five pages"}}},
    ).json()

    response = client.get(
        f"/api/briefs/{saved['id']}/export",
        headers={"X-Project-Token": saved["access_token"]},
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "The PDF export could not be generated."
    assert "private filesystem path" not in response.text
    assert "document contents" not in response.text


@pytest.mark.skipif(not __import__("os").getenv("TEST_POSTGRES_URL"), reason="TEST_POSTGRES_URL is only set in PostgreSQL CI")
def test_postgres_project_api_save_reopen_edit_restore_and_pdf(monkeypatch):
    import os
    import uuid

    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_POSTGRES_URL"])
    monkeypatch.delenv("BRIEFLENS_DB_PATH", raising=False)
    client = TestClient(app)
    marker = str(uuid.uuid4())
    original = {
        "request": f"Build a bakery website {marker}",
        "result": {"original_request": f"Build a bakery website {marker}", "missing_fields": [], "client_questions": []},
        "brief": {"project_name": "Bakery website", "revision_marker": marker},
        "briefEdits": {},
        "deliverables": [],
        "clientReply": "",
        "clientAnswers": {},
    }

    saved_response = client.post("/api/briefs", json={"data": original})
    assert saved_response.status_code == 201
    saved = saved_response.json()
    project_id, token = saved["id"], saved["access_token"]
    headers = {"X-Project-Token": token}

    try:
        reopened = client.get(f"/api/briefs/{project_id}", headers=headers)
        assert reopened.status_code == 200
        assert reopened.json()["data"] == original

        edited = {**original, "brief": {**original["brief"], "project_name": "Updated bakery"}}
        update = client.patch(
            f"/api/briefs/{project_id}",
            headers=headers,
            json={"data": edited, "expected_version": 1},
        )
        assert update.status_code == 200
        assert update.json()["version"] == 2

        history = client.get(f"/api/briefs/{project_id}/versions", headers=headers)
        assert history.status_code == 200
        assert [item["version"] for item in history.json()["versions"]] == [2, 1]

        restored = client.post(
            f"/api/briefs/{project_id}/restore",
            headers=headers,
            json={"version": 1},
        )
        assert restored.status_code == 200
        assert restored.json()["version"] == 3
        assert restored.json()["data"]["brief"]["project_name"] == "Bakery website"

        pdf = client.get(f"/api/briefs/{project_id}/export", headers=headers)
        assert pdf.status_code == 200
        assert pdf.headers["content-type"] == "application/pdf"
        assert pdf.content.startswith(b"%PDF")
    finally:
        client.delete(f"/api/briefs/{project_id}", headers=headers)



@pytest.mark.skipif(not __import__("os").getenv("TEST_POSTGRES_URL"), reason="TEST_POSTGRES_URL is only set in PostgreSQL CI")
def test_postgres_project_api_reconcile_reply_and_reject_closed_gap(monkeypatch):
    import os
    import uuid

    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_POSTGRES_URL"])
    monkeypatch.delenv("BRIEFLENS_DB_PATH", raising=False)
    client = TestClient(app)
    marker = str(uuid.uuid4())
    original = {
        "request": f"Build a bakery website {marker}",
        "result": {
            "original_request": f"Build a bakery website {marker}",
            "missing_fields": [
                {"field": "Page count", "value": "TBC", "priority": "high"},
                {"field": "Budget", "value": "TBC", "priority": "medium"},
            ],
            "client_questions": [
                {"question": "How many pages?", "priority": "high", "linked_gap": "Page count"},
                {"question": "What is the budget?", "priority": "medium", "linked_gap": "Budget"},
            ],
        },
        "brief": {"project_name": "Bakery website", "page_count": "TBC", "budget": "TBC"},
        "briefEdits": {},
        "deliverables": [],
        "client_responses": [],
    }
    created = client.post("/api/briefs", json={"data": original})
    assert created.status_code == 201
    saved = created.json()
    project_id, token = saved["id"], saved["access_token"]
    headers = {"X-Project-Token": token}

    try:
        reconciled = client.post(
            f"/api/briefs/{project_id}/reconcile",
            headers=headers,
            json={
                "linked_gap": "Page count",
                "question": "How many pages?",
                "answer": "Five pages",
            },
        )
        assert reconciled.status_code == 200
        payload = reconciled.json()
        assert payload["version"] == 2
        assert payload["reconciliation"]["after"] == "Five pages"
        assert payload["data"]["brief"]["page_count"] == "Five pages"
        assert payload["data"]["result"]["brief"]["page_count"] == "Five pages"
        assert [gap["field"] for gap in payload["data"]["result"]["missing_fields"]] == ["Budget"]
        assert payload["data"]["result"]["client_questions"][0]["answered"] is True
        assert payload["data"]["client_responses"][0]["answer"] == "Five pages"

        history = client.get(f"/api/briefs/{project_id}/versions", headers=headers)
        assert history.status_code == 200
        assert [item["version"] for item in history.json()["versions"]] == [2, 1]

        duplicate = client.post(
            f"/api/briefs/{project_id}/reconcile",
            headers=headers,
            json={
                "linked_gap": "Page count",
                "question": "How many pages?",
                "answer": "Six pages",
            },
        )
        assert duplicate.status_code == 409
        latest = client.get(f"/api/briefs/{project_id}", headers=headers)
        assert latest.status_code == 200
        assert latest.json()["version"] == 2
        assert latest.json()["data"]["brief"]["page_count"] == "Five pages"
    finally:
        client.delete(f"/api/briefs/{project_id}", headers=headers)


@pytest.mark.skipif(not __import__("os").getenv("TEST_POSTGRES_URL"), reason="TEST_POSTGRES_URL is only set in PostgreSQL CI")
def test_postgres_project_api_concurrent_replies_only_commit_one_answer(monkeypatch):
    import os
    import threading
    import uuid
    from concurrent.futures import ThreadPoolExecutor

    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_POSTGRES_URL"])
    monkeypatch.delenv("BRIEFLENS_DB_PATH", raising=False)
    client = TestClient(app)
    marker = str(uuid.uuid4())
    original = {
        "request": f"Build a booking website {marker}",
        "result": {
            "original_request": f"Build a booking website {marker}",
            "missing_fields": [{"field": "Budget", "value": "TBC", "priority": "high"}],
            "client_questions": [{"question": "What is the budget?", "priority": "high", "linked_gap": "Budget"}],
        },
        "brief": {"project_name": "Booking website", "budget": "TBC"},
        "briefEdits": {},
        "deliverables": [],
        "client_responses": [],
    }
    created = client.post("/api/briefs", json={"data": original})
    assert created.status_code == 201
    saved = created.json()
    project_id, token = saved["id"], saved["access_token"]
    headers = {"X-Project-Token": token}

    try:
        # Force both requests to read version 1 before either can attempt its write.
        original_get = brief_routes.project_store.get_project
        read_barrier = threading.Barrier(2)
        call_lock = threading.Lock()
        read_count = 0

        def synchronized_get(*args, **kwargs):
            nonlocal read_count
            project = original_get(*args, **kwargs)
            should_wait = False
            with call_lock:
                if read_count < 2:
                    read_count += 1
                    should_wait = True
            if should_wait:
                read_barrier.wait(timeout=10)
            return project

        monkeypatch.setattr(brief_routes.project_store, "get_project", synchronized_get)

        def submit_answer(answer):
            with TestClient(app) as concurrent_client:
                return concurrent_client.post(
                    f"/api/briefs/{project_id}/reconcile",
                    headers=headers,
                    json={"linked_gap": "Budget", "question": "What is the budget?", "answer": answer},
                )

        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(submit_answer, ["$500", "$750"]))

        assert sorted(response.status_code for response in responses) == [200, 409]
        monkeypatch.setattr(brief_routes.project_store, "get_project", original_get)

        latest = client.get(f"/api/briefs/{project_id}", headers=headers)
        assert latest.status_code == 200
        payload = latest.json()
        assert payload["version"] == 2
        assert payload["data"]["brief"]["budget"] in {"$500", "$750"}
        assert len(payload["data"]["client_responses"]) == 1
        assert payload["data"]["client_responses"][0]["answer"] == payload["data"]["brief"]["budget"]

        history = client.get(f"/api/briefs/{project_id}/versions", headers=headers)
        assert [item["version"] for item in history.json()["versions"]] == [2, 1]
    finally:
        monkeypatch.setattr(brief_routes.project_store, "get_project", original_get)
        client.delete(f"/api/briefs/{project_id}", headers=headers)


@pytest.mark.skipif(not __import__("os").getenv("TEST_POSTGRES_URL"), reason="TEST_POSTGRES_URL is only set in PostgreSQL CI")
def test_postgres_project_token_cannot_access_another_projects_data_or_actions(monkeypatch):
    import os
    import uuid

    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_POSTGRES_URL"])
    monkeypatch.delenv("BRIEFLENS_DB_PATH", raising=False)
    client = TestClient(app)
    marker = str(uuid.uuid4())
    first = client.post(
        "/api/briefs",
        json={"data": {"request": f"Private project A {marker}", "brief": {"name": "A"}}},
    ).json()
    second = client.post(
        "/api/briefs",
        json={"data": {"request": f"Private project B {marker}", "brief": {"name": "B"}}},
    ).json()
    project_id = second["id"]
    wrong_headers = {"X-Project-Token": first["access_token"]}

    try:
        requests = [
            ("get", f"/api/briefs/{project_id}", None),
            ("patch", f"/api/briefs/{project_id}", {"data": {"brief": {"name": "Tampered"}}}),
            ("get", f"/api/briefs/{project_id}/versions", None),
            ("post", f"/api/briefs/{project_id}/restore", {"version": 1}),
            ("get", f"/api/briefs/{project_id}/export", None),
            ("delete", f"/api/briefs/{project_id}", None),
        ]
        for method, url, payload in requests:
            kwargs = {"headers": wrong_headers}
            if payload is not None:
                kwargs["json"] = payload
            response = client.request(method.upper(), url, **kwargs)
            assert response.status_code == 404, (method, url, response.text)

        correct_headers = {"X-Project-Token": second["access_token"]}
        unchanged = client.get(f"/api/briefs/{project_id}", headers=correct_headers)
        assert unchanged.status_code == 200
        assert unchanged.json()["data"]["brief"] == {"name": "B"}
        assert unchanged.json()["version"] == 1
    finally:
        client.delete(f"/api/briefs/{first['id']}", headers={"X-Project-Token": first["access_token"]})
        client.delete(f"/api/briefs/{project_id}", headers={"X-Project-Token": second["access_token"]})


@pytest.mark.skipif(not __import__("os").getenv("TEST_POSTGRES_URL"), reason="TEST_POSTGRES_URL is only set in PostgreSQL CI")
def test_postgres_project_api_rejects_stale_whole_project_update(monkeypatch):
    import os
    import uuid

    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_POSTGRES_URL"])
    monkeypatch.delenv("BRIEFLENS_DB_PATH", raising=False)
    client = TestClient(app)
    marker = str(uuid.uuid4())
    original = {"request": f"Version conflict test {marker}", "brief": {"project_name": "Original"}}
    created = client.post("/api/briefs", json={"data": original})
    assert created.status_code == 201
    saved = created.json()
    project_id, token = saved["id"], saved["access_token"]
    headers = {"X-Project-Token": token}

    try:
        current = {**original, "brief": {"project_name": "First accepted edit"}}
        accepted = client.patch(
            f"/api/briefs/{project_id}",
            headers=headers,
            json={"data": current, "expected_version": 1},
        )
        assert accepted.status_code == 200
        assert accepted.json()["version"] == 2

        stale = {**original, "brief": {"project_name": "Stale editor overwrite"}}
        rejected = client.patch(
            f"/api/briefs/{project_id}",
            headers=headers,
            json={"data": stale, "expected_version": 1},
        )
        assert rejected.status_code == 409
        assert "changed while your answer was being saved" in rejected.json()["detail"]

        latest = client.get(f"/api/briefs/{project_id}", headers=headers)
        assert latest.status_code == 200
        assert latest.json()["version"] == 2
        assert latest.json()["data"]["brief"]["project_name"] == "First accepted edit"
        history = client.get(f"/api/briefs/{project_id}/versions", headers=headers)
        assert [item["version"] for item in history.json()["versions"]] == [2, 1]
    finally:
        client.delete(f"/api/briefs/{project_id}", headers=headers)


def test_pdf_export_failure_returns_generic_server_error_without_leaking_details(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "pdf-failure.sqlite3"))
    client = TestClient(app)
    created = client.post(
        "/api/briefs",
        json={"data": {"request": "PDF failure recovery", "brief": {"project_name": "Test"}}},
    )
    assert created.status_code == 201
    saved = created.json()
    project_id = saved["id"]
    headers = {"X-Project-Token": saved["access_token"]}
    secret = "INTERNAL_PDF_PATH_SECRET"

    def fail_pdf(_payload):
        raise RuntimeError(secret)

    monkeypatch.setattr(brief_routes, "build_project_pdf", fail_pdf)
    try:
        response = client.get(f"/api/briefs/{project_id}/export", headers=headers)
        assert response.status_code == 500
        assert response.json()["detail"] == "The PDF export could not be generated."
        assert secret not in response.text
    finally:
        client.delete(f"/api/briefs/{project_id}", headers=headers)


def test_project_storage_failure_maps_to_retryable_503_without_leaking_details(monkeypatch):
    from fastapi import HTTPException

    secret = "INTERNAL_DATABASE_CONNECTION_SECRET"

    def fail_storage(*_args, **_kwargs):
        raise RuntimeError(secret)

    monkeypatch.setattr(brief_routes.project_store, "get_project", fail_storage)
    with pytest.raises(HTTPException) as exc_info:
        brief_routes.retrieve_project("project-id", "project-token")

    assert exc_info.value.status_code == 503
    assert "temporarily unavailable" in exc_info.value.detail
    assert secret not in exc_info.value.detail
