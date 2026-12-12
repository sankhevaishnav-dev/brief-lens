from concurrent.futures import ThreadPoolExecutor
import os
import uuid

import pytest

from app.services import project_store


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "brief-lens-test.sqlite3"))
    project_store.initialize_store()


def test_create_and_retrieve_project_requires_access_token(isolated_database):
    created = project_store.create_project({"brief": {"scope": "TBC"}})

    assert created["id"]
    assert created["access_token"]
    assert created["version"] == 1
    assert project_store.get_project(created["id"], "wrong-token") is None

    retrieved = project_store.get_project(created["id"], created["access_token"])
    assert retrieved["data"] == {"brief": {"scope": "TBC"}}


def test_update_creates_immutable_version_and_restore_creates_new_version(isolated_database):
    created = project_store.create_project({"brief": {"scope": "TBC"}})
    token = created["access_token"]

    updated = project_store.update_project(
        created["id"], token, {"brief": {"scope": "Five-page website"}}
    )
    assert updated["version"] == 2

    versions = project_store.list_versions(created["id"], token)
    assert [item["version"] for item in versions] == [2, 1]
    assert versions[1]["data"]["brief"]["scope"] == "TBC"

    restored = project_store.restore_version(created["id"], token, 1)
    assert restored["version"] == 3
    assert restored["data"]["brief"]["scope"] == "TBC"

    history = project_store.list_versions(created["id"], token)
    assert [item["version"] for item in history] == [3, 2, 1]


def test_restore_rejects_snapshot_if_project_changes_during_restore(isolated_database, monkeypatch):
    created = project_store.create_project({"brief": {"scope": "Original"}})
    project_id, token = created["id"], created["access_token"]
    project_store.update_project(project_id, token, {"brief": {"scope": "Version two"}})

    original_update = project_store.update_project
    concurrent_write = {"done": False}

    def update_with_intervening_write(project_id_arg, token_arg, payload, expected_version=None):
        if expected_version is not None and not concurrent_write["done"]:
            concurrent_write["done"] = True
            original_update(
                project_id_arg,
                token_arg,
                {"brief": {"scope": "Newer concurrent update"}},
            )
        return original_update(
            project_id_arg,
            token_arg,
            payload,
            expected_version=expected_version,
        )

    monkeypatch.setattr(project_store, "update_project", update_with_intervening_write)

    with pytest.raises(project_store.ProjectVersionConflict):
        project_store.restore_version(project_id, token, 1)

    latest = project_store.get_project(project_id, token)
    assert latest["version"] == 3
    assert latest["data"]["brief"]["scope"] == "Newer concurrent update"
    history = project_store.list_versions(project_id, token)
    assert [item["version"] for item in history] == [3, 2, 1]


def test_delete_removes_project_and_cascades_version_history(isolated_database):
    created = project_store.create_project({"name": "Bakery"})
    project_id, token = created["id"], created["access_token"]

    assert project_store.delete_project(project_id, token) is True
    assert project_store.get_project(project_id, token) is None
    assert project_store.list_versions(project_id, token) is None
    assert project_store.delete_project(project_id, token) is False


def test_invalid_token_cannot_update_or_read_history(isolated_database):
    created = project_store.create_project({"name": "Private project"})

    assert project_store.update_project(created["id"], "invalid", {"name": "Changed"}) is None
    assert project_store.list_versions(created["id"], "invalid") is None
    assert project_store.get_project(created["id"], created["access_token"])["data"]["name"] == "Private project"


def test_stale_snapshot_update_is_rejected_without_overwriting_latest_data(isolated_database):
    created = project_store.create_project(
        {"brief": {"page_count": "TBC", "budget": "TBC"}}
    )
    project_id, token = created["id"], created["access_token"]
    stale_version = created["version"]

    first_update = {
        "brief": {"page_count": "Five pages", "budget": "TBC"},
    }
    second_update_from_same_snapshot = {
        "brief": {"page_count": "TBC", "budget": "$5,000"},
    }

    saved = project_store.update_project(
        project_id, token, first_update, expected_version=stale_version
    )
    assert saved["version"] == 2

    with pytest.raises(project_store.ProjectVersionConflict):
        project_store.update_project(
            project_id, token, second_update_from_same_snapshot,
            expected_version=stale_version,
        )

    latest = project_store.get_project(project_id, token)
    assert latest["version"] == 2
    assert latest["data"]["brief"] == {
        "page_count": "Five pages",
        "budget": "TBC",
    }
    versions = project_store.list_versions(project_id, token)
    assert [item["version"] for item in versions] == [2, 1]


def test_concurrent_updates_allocate_unique_versions_atomically(isolated_database):
    created = project_store.create_project({"revision": 0})
    project_id = created["id"]
    token = created["access_token"]

    def update(revision):
        return project_store.update_project(project_id, token, {"revision": revision})

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(update, range(1, 9)))

    assert all(result is not None for result in results)
    assert sorted(result["version"] for result in results) == list(range(2, 10))
    versions = project_store.list_versions(project_id, token)
    assert sorted(item["version"] for item in versions) == list(range(1, 10))


def test_sqlite_is_the_local_default_without_database_url(isolated_database, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert project_store._postgres_url() is None
    created = project_store.create_project({"environment": "local"})
    assert project_store.get_project(created["id"], created["access_token"])["data"]["environment"] == "local"



@pytest.mark.skipif(not os.getenv("TEST_POSTGRES_URL"), reason="TEST_POSTGRES_URL is only set in PostgreSQL CI")
def test_postgres_create_update_restore_and_delete(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_POSTGRES_URL"])
    monkeypatch.delenv("BRIEFLENS_DB_PATH", raising=False)
    project_store.initialize_store()

    created = project_store.create_project({"run": str(uuid.uuid4()), "value": "initial"})
    project_id, token = created["id"], created["access_token"]
    try:
        updated = project_store.update_project(project_id, token, {"value": "updated"})
        assert updated["version"] == 2
        history = project_store.list_versions(project_id, token)
        assert [item["version"] for item in history] == [2, 1]
        restored = project_store.restore_version(project_id, token, 1)
        assert restored["version"] == 3
        assert restored["data"]["value"] == "initial"
        assert project_store.get_project(project_id, token)["version"] == 3
    finally:
        assert project_store.delete_project(project_id, token) is True
