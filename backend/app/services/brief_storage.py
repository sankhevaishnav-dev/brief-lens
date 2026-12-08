import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


def _database_path() -> Path:
    configured = os.getenv("BRIEFLENS_DB_PATH")
    if configured:
        path = Path(configured)
    else:
        path = Path(__file__).resolve().parents[2] / "data" / "briefs.sqlite3"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _connect():
    connection = sqlite3.connect(_database_path(), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS briefs (
            id TEXT PRIMARY KEY,
            payload TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    return connection


def save_brief(payload: dict, brief_id: str | None = None) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    identifier = brief_id or str(uuid4())
    with _connect() as connection:
        existing = connection.execute(
            "SELECT created_at FROM briefs WHERE id = ?", (identifier,)
        ).fetchone()
        created_at = existing["created_at"] if existing else now
        connection.execute(
            """
            INSERT INTO briefs (id, payload, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                payload = excluded.payload,
                updated_at = excluded.updated_at
            """,
            (identifier, json.dumps(payload, ensure_ascii=False), created_at, now),
        )
    return {"id": identifier, "created_at": created_at, "updated_at": now, **payload}


def get_brief(brief_id: str) -> dict | None:
    with _connect() as connection:
        row = connection.execute(
            "SELECT id, payload, created_at, updated_at FROM briefs WHERE id = ?",
            (brief_id,),
        ).fetchone()
    if not row:
        return None
    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        **json.loads(row["payload"]),
    }


def list_briefs(limit: int = 50) -> list[dict]:
    with _connect() as connection:
        rows = connection.execute(
            "SELECT id, payload, created_at, updated_at FROM briefs ORDER BY updated_at DESC LIMIT ?",
            (max(1, min(limit, 100)),),
        ).fetchall()
    return [
        {
            "id": row["id"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            **json.loads(row["payload"]),
        }
        for row in rows
    ]


def update_brief(brief_id: str, changes: dict) -> dict | None:
    current = get_brief(brief_id)
    if current is None:
        return None
    payload = {key: value for key, value in current.items()
               if key not in {"id", "created_at", "updated_at"}}
    payload.update(changes)
    return save_brief(payload, brief_id=brief_id)


def delete_brief(brief_id: str) -> bool:
    with _connect() as connection:
        cursor = connection.execute("DELETE FROM briefs WHERE id = ?", (brief_id,))
        return cursor.rowcount > 0
