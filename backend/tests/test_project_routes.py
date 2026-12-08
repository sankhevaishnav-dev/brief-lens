from app.routes import briefs
from app.schemas.brief import (
    FollowUpReconciliationRequest,
    ProjectSaveRequest,
    ProjectUpdateRequest,
    RestoreVersionRequest,
)


def test_project_api_functions_cover_save_edit_history_restore_and_delete(tmp_path, monkeypatch):
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "routes.sqlite3"))
    created = briefs.save_project(ProjectSaveRequest(data={"request": "Build a website", "brief": {"scope": "TBC"}}))
    project_id = created["id"]
    token = created["access_token"]

    assert briefs.retrieve_project(project_id, token)["data"]["brief"]["scope"] == "TBC"

    updated = briefs.edit_project(
        project_id,
        ProjectUpdateRequest(data={"request": "Build a website", "brief": {"scope": "Five pages"}}),
        token,
    )
    assert updated["version"] == 2

    history = briefs.project_versions(project_id, token)["versions"]
    assert [item["version"] for item in history] == [2, 1]

    restored = briefs.restore_project_version(project_id, RestoreVersionRequest(version=1), token)
    assert restored["version"] == 3
    assert restored["data"]["brief"]["scope"] == "TBC"

    assert briefs.remove_project(project_id, token) is None


def test_pdf_export_endpoint_returns_pdf_for_authorized_project(tmp_path, monkeypatch):
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "pdf.sqlite3"))
    payload = {
        "request": "Build a bakery website.",
        "result": {
            "original_request": "Build a bakery website.",
            "requirements": [],
            "missing_fields": [],
            "critical_blockers": [],
            "deliverables": [],
            "client_questions": [],
            "brief": {"project_overview": "Bakery website"},
            "readiness_score": {"score": 50, "resolved_fields": 1, "total_fields": 2},
        },
        "brief": {"project_overview": "Bakery website"},
        "briefEdits": {},
        "deliverables": [],
    }
    created = briefs.save_project(ProjectSaveRequest(data=payload))
    response = briefs.export_project_pdf(created["id"], created["access_token"])

    assert response.media_type == "application/pdf"
    assert response.body.startswith(b"%PDF-")


def test_reconcile_endpoint_detects_followup_deadline_conflict():
    response = briefs.reconcile_client_reply(FollowUpReconciliationRequest(
        original_request="Build a website by 15 December 2026.",
        client_reply="The deadline is now 20 December 2026.",
    ))
    assert response["review_required"] is True
    assert response["conflicts"][0]["type"] == "deadline"
