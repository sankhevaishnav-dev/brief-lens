from concurrent.futures import ThreadPoolExecutor

import pytest

from app.services import project_store


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("BRIEFLENS_DB_PATH", str(tmp_path / "brief-lens-test.sqlite3"))
    project_store.initialize_store()


def test_create_and_retrieve_project_requires_access_token(isolated_database):
    created = project_store.create_project({"brief": {"scope": "TBC"}})
    assert created["version"] == 1
    assert project_store.get_project(created["id"], "wrong-token") is None
    assert project_store.get_project(created["id"], created["access_token"])["data"] == {"brief": {"scope": "TBC"}}


def test_update_creates_immutable_version_and_restore_creates_new_version(isolated_database):
    created = project_store.create_project({"brief": {"scope": "TBC"}})
    token = created["access_token"]
    updated = project_store.update_project(created["id"], token, {"brief": {"scope": "Five pages"}})
    assert updated["version"] == 2
    versions = project_store.list_versions(created["id"], token)
    assert [item["version"] for item in versions] == [2, 1]
    restored = project_store.restore_version(created["id"], token, 1)
    assert restored["version"] == 3
    assert restored["data"]["brief"]["scope"] == "TBC"


def test_delete_removes_project_and_version_history(isolated_database):
    created = project_store.create_project({"name": "Bakery"})
    assert project_store.delete_project(created["id"], created["access_token"]) is True
    assert project_store.get_project(created["id"], created["access_token"]) is None


def test_concurrent_updates_allocate_unique_versions(isolated_database):
    created = project_store.create_project({"revision": 0})
    def update(revision):
        return project_store.update_project(created["id"], created["access_token"], {"revision": revision})
    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(update, range(1, 9)))
    assert sorted(item["version"] for item in results) == list(range(2, 10))
