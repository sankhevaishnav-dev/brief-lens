"""Token-protected project storage.

Use Neon/PostgreSQL when DATABASE_URL is configured. SQLite remains available
for isolated local development and the existing unit-test suite.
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


def _postgres_url() -> str | None:
    return os.getenv("DATABASE_URL") or None


def _connect():
    url = _postgres_url()
    if url:
        import psycopg
        from psycopg.rows import dict_row

        return psycopg.connect(url, connect_timeout=10, row_factory=dict_row)
    configured = os.getenv("BRIEFLENS_DB_PATH", "brief_lens.db")
    path = Path(configured)
    if path.parent != Path("."):
        path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(path), timeout=10)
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


def _execute(connection, query: str, params=()):
    if isinstance(connection, sqlite3.Connection):
        return connection.execute(query, params)
    return connection.execute(query.replace("?", "%s"), params)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _decode(payload: str) -> dict[str, Any]:
    return json.loads(payload)


def initialize_store() -> None:
    if _postgres_url():
        statements = (
            """CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                token_hash TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                version INTEGER NOT NULL DEFAULT 1
            )""",
            """CREATE TABLE IF NOT EXISTS project_versions (
                id BIGSERIAL PRIMARY KEY,
                project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
                version INTEGER NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(project_id, version)
            )""",
            """CREATE INDEX IF NOT EXISTS idx_project_versions_project
                ON project_versions(project_id, version DESC)""",
        )
        with _connection() as connection:
            for statement in statements:
                connection.execute(statement)
        return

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
        _execute(
            connection,
            """INSERT INTO projects (id, token_hash, payload, created_at, updated_at, version)
               VALUES (?, ?, ?, ?, ?, 1)""",
            (project_id, _token_hash(access_token), serialized, now, now),
        )
        _execute(
            connection,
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


def _authorized_row(project_id: str, access_token: str):
    initialize_store()
    with _connection() as connection:
        row = _execute(
            connection, "SELECT * FROM projects WHERE id = ?", (project_id,)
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


class ProjectVersionConflict(Exception):
    """Raised when a write is based on a stale project snapshot."""


def update_project(
    project_id: str,
    access_token: str,
    payload: dict[str, Any],
    expected_version: int | None = None,
) -> dict[str, Any] | None:
    """Authorize and allocate a unique version while holding a row lock.

    When expected_version is supplied, reject stale snapshots instead of
    allowing a later whole-payload write to overwrite an intervening update.
    """
    now = _now()
    serialized = json.dumps(payload, ensure_ascii=False)
    with _connection() as connection:
        if isinstance(connection, sqlite3.Connection):
            connection.execute("BEGIN IMMEDIATE")
            query = "SELECT * FROM projects WHERE id = ?"
        else:
            query = "SELECT * FROM projects WHERE id = ? FOR UPDATE"
        row = _execute(connection, query, (project_id,)).fetchone()
        if row is None or not hmac.compare_digest(
            row["token_hash"], _token_hash(access_token)
        ):
            return None
        if expected_version is not None and row["version"] != expected_version:
            raise ProjectVersionConflict(
                f"Expected project version {expected_version}, found {row['version']}."
            )
        next_version = row["version"] + 1
        _execute(
            connection,
            """UPDATE projects SET payload = ?, updated_at = ?, version = ?
               WHERE id = ?""",
            (serialized, now, next_version, project_id),
        )
        _execute(
            connection,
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
        rows = _execute(
            connection,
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
        snapshot = _execute(
            connection,
            """SELECT payload FROM project_versions
               WHERE project_id = ? AND version = ?""",
            (project_id, version),
        ).fetchone()
    if snapshot is None:
        return None
    # Bind the restore to the version observed immediately before the write.
    # update_project rechecks this under its row lock, so an edit that lands
    # between this read and the restore cannot be silently overwritten.
    current = get_project(project_id, access_token)
    if current is None:
        return None
    return update_project(
        project_id,
        access_token,
        _decode(snapshot["payload"]),
        expected_version=current["version"],
    )


def delete_project(project_id: str, access_token: str) -> bool:
    if _authorized_row(project_id, access_token) is None:
        return False
    with _connection() as connection:
        cursor = _execute(connection, "DELETE FROM projects WHERE id = ?", (project_id,))
    return cursor.rowcount == 1
