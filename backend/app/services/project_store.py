"""SQLite persistence for BriefLens projects and immutable snapshots.

Project IDs are identifiers, not authorization. Every read/write requires the
unguessable project access token returned at creation time. Store that token
client-side only when the user chooses to save a project.
"""
import hashlib
from contextlib import contextmanager
import hmac
import json
import os
import secrets
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _database_path() -> str:
    configured = os.getenv("BRIEFLENS_DB_PATH", "brief_lens.db")
    path = Path(configured)
    if path.parent != Path("."):
        path.parent.mkdir(parents=True, exist_ok=True)
    return str(path)


def _connect() -> sqlite3.Connection:
    connection = sqlite3.connect(_database_path(), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def _connection():
    connection = _connect()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _decode(payload: str) -> dict[str, Any]:
    return json.loads(payload)


def initialize_store() -> None:
    with _connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                token_hash TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                version INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS project_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
                version INTEGER NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(project_id, version)
            );
            CREATE INDEX IF NOT EXISTS idx_project_versions_project
                ON project_versions(project_id, version DESC);
            """
        )


def create_project(payload: dict[str, Any]) -> dict[str, Any]:
    initialize_store()
    project_id = str(uuid.uuid4())
    access_token = secrets.token_urlsafe(32)
    now = _now()
    serialized = json.dumps(payload, ensure_ascii=False)
    with _connection() as connection:
        connection.execute(
            """INSERT INTO projects (id, token_hash, payload, created_at, updated_at, version)
               VALUES (?, ?, ?, ?, ?, 1)""",
            (project_id, _token_hash(access_token), serialized, now, now),
        )
        connection.execute(
            """INSERT INTO project_versions (project_id, version, payload, created_at)
               VALUES (?, 1, ?, ?)""",
            (project_id, serialized, now),
        )
    return {
        "id": project_id,
        "access_token": access_token,
        "version": 1,
        "created_at": now,
        "updated_at": now,
        "data": payload,
    }


def _authorized_row(project_id: str, access_token: str) -> sqlite3.Row | None:
    initialize_store()
    with _connection() as connection:
        row = connection.execute(
            "SELECT * FROM projects WHERE id = ?", (project_id,)
        ).fetchone()
    if row is None or not hmac.compare_digest(row["token_hash"], _token_hash(access_token)):
        return None
    return row


def get_project(project_id: str, access_token: str) -> dict[str, Any] | None:
    row = _authorized_row(project_id, access_token)
    if row is None:
        return None
    return {
        "id": row["id"],
        "version": row["version"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "data": _decode(row["payload"]),
    }


def update_project(project_id: str, access_token: str, payload: dict[str, Any]) -> dict[str, Any] | None:
    """Atomically authorize, increment the version and persist its snapshot."""
    now = _now()
    serialized = json.dumps(payload, ensure_ascii=False)
    with _connection() as connection:
        # Serialise competing writers so two requests cannot allocate the same
        # next version or overwrite one another using a stale version number.
        connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT * FROM projects WHERE id = ?", (project_id,)
        ).fetchone()
        if row is None or not hmac.compare_digest(
            row["token_hash"], _token_hash(access_token)
        ):
            return None
        next_version = row["version"] + 1
        connection.execute(
            """UPDATE projects SET payload = ?, updated_at = ?, version = ?
               WHERE id = ?""",
            (serialized, now, next_version, project_id),
        )
        connection.execute(
            """INSERT INTO project_versions (project_id, version, payload, created_at)
               VALUES (?, ?, ?, ?)""",
            (project_id, next_version, serialized, now),
        )
        created_at = row["created_at"]
    return {
        "id": project_id,
        "version": next_version,
        "created_at": created_at,
        "updated_at": now,
        "data": payload,
    }

def list_versions(project_id: str, access_token: str) -> list[dict[str, Any]] | None:
    if _authorized_row(project_id, access_token) is None:
        return None
    with _connection() as connection:
        rows = connection.execute(
            """SELECT version, payload, created_at FROM project_versions
               WHERE project_id = ? ORDER BY version DESC""",
            (project_id,),
        ).fetchall()
    return [
        {"version": row["version"], "created_at": row["created_at"], "data": _decode(row["payload"])}
        for row in rows
    ]


def restore_version(project_id: str, access_token: str, version: int) -> dict[str, Any] | None:
    if _authorized_row(project_id, access_token) is None:
        return None
    with _connection() as connection:
        snapshot = connection.execute(
            """SELECT payload FROM project_versions
               WHERE project_id = ? AND version = ?""",
            (project_id, version),
        ).fetchone()
    if snapshot is None:
        return None
    # Restore as a new version; never overwrite or erase historical evidence.
    return update_project(project_id, access_token, _decode(snapshot["payload"]))


def delete_project(project_id: str, access_token: str) -> bool:
    if _authorized_row(project_id, access_token) is None:
        return False
    with _connection() as connection:
        cursor = connection.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    return cursor.rowcount == 1
