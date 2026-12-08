from app.services import brief_storage


def test_sqlite_brief_create_read_update_and_list(tmp_path, monkeypatch):
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "briefs.sqlite3"))

    created = brief_storage.save_brief({
        "original_request": "Build a bakery website.",
        "brief": {"project_overview": "Bakery website"},
    })
    assert created["id"]
    assert brief_storage.get_brief(created["id"])["original_request"] == "Build a bakery website."

    updated = brief_storage.update_brief(created["id"], {
        "client_responses": {"0": "Launch in March"},
    })
    assert updated["client_responses"]["0"] == "Launch in March"
    assert updated["brief"]["project_overview"] == "Bakery website"
    assert len(brief_storage.list_briefs()) == 1


def test_sqlite_update_returns_none_for_unknown_brief(tmp_path, monkeypatch):
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "briefs.sqlite3"))
    assert brief_storage.update_brief("missing-id", {"brief": {}}) is None
