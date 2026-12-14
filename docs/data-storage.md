# BriefLens project storage and data lifecycle

This document describes the storage implementation visible in `backend/app/services/project_store.py` and the API behavior in `backend/app/routes/briefs.py`. It is a technical description, not a privacy policy, retention guarantee, or security certification.

## Storage selection

| Configuration | Storage used | Purpose |
|---|---|---|
| `DATABASE_URL` is set | PostgreSQL via psycopg | Hosted/server-side project storage (Neon in the configured candidate environment) |
| `DATABASE_URL` is absent | SQLite | Local development and isolated tests |
| `BRIEFLENS_DB_PATH` | SQLite file path override | Local storage path; defaults to `brief_lens.db` |

The application initializes its tables at runtime. No separate Alembic migration system is present in the inspected storage module.

## Tables

### `projects`

| Column | Purpose |
|---|---|
| `id` | UUID project identifier; primary key |
| `token_hash` | SHA-256 hash of the project access token |
| `payload` | JSON-serialized saved project data |
| `created_at` | Creation timestamp |
| `updated_at` | Last update timestamp |
| `version` | Current project version, starting at 1 |

### `project_versions`

| Column | Purpose |
|---|---|
| `id` | Database-generated row identifier |
| `project_id` | Foreign key to `projects.id`, with cascade delete |
| `version` | Version number for the project |
| `payload` | Immutable JSON snapshot for that version |
| `created_at` | Snapshot timestamp |

A unique constraint on `(project_id, version)` prevents duplicate version numbers. An index supports descending version-history reads.

## Project access and token handling

- Project creation generates a random URL-safe access token and returns it to the caller once.
- The database stores the SHA-256 token hash, not the raw token.
- Reads and mutations compare the presented token hash with the stored hash using constant-time comparison.
- The frontend stores the project ID and access token in browser `localStorage` so the same browser profile can reopen the project.
- The token is a bearer credential. Anyone who obtains it may access that project. The current implementation has no user accounts, multi-factor authentication, role-based access control, or cross-device project discovery.

## Versioning and concurrency

- Creating a project stores version 1 and an initial snapshot.
- Updating a project increments the version and writes a new snapshot.
- When an expected version is supplied, an update based on a stale snapshot raises a conflict rather than overwriting a newer edit.
- PostgreSQL updates lock the project row with `SELECT ... FOR UPDATE`; SQLite updates use `BEGIN IMMEDIATE`.
- Restoring an earlier snapshot creates a new version; it does not delete intervening history.
- Deleting a project cascades to its version snapshots.

These behaviors have automated unit/route coverage. A real two-browser concurrent-edit walkthrough on the submitted candidate is still a separate manual acceptance test.

## Client reply reconciliation and export

Client answers are applied only to a currently open linked gap. The route updates the associated brief field, records before/after values, removes the resolved gap, marks the linked question answered, recalculates derived blockers/readiness and saves a new version.

PDF export reads the saved project state, including the current brief, edited-field provenance and recorded client responses. The PDF explicitly distinguishes follow-up answers from original-request source quotes. The PDF is generated in memory and returned as an attachment; the export service does not write the request payload to a temporary file.

## Retention, deletion and operational limitations

- The application does not define a user-facing retention period or scheduled expiry for saved projects.
- A project can be deleted through the token-protected delete endpoint; the version history is deleted through the database cascade.
- Database backups, provider retention and infrastructure logs are governed by the configured hosting/database providers. The application does not guarantee provider-side deletion from backups or logs.
- There is no user-facing token rotation/revocation flow. Deleting the project is the available project-level removal operation in the current API.
- The browser-local project reference/token remains in that browser profile until the workspace data is cleared by the user or application behavior.
- Do not store unnecessary confidential or sensitive client information. Avoid shared browser profiles and never share project tokens.

## Verification boundaries

Automated tests cover token isolation, project create/read/update/delete, version history, restore, stale-version conflicts, concurrent version allocation, route lifecycle and PDF export. CI also runs a PostgreSQL service container for the backend suite. These tests do not replace a live hosted database outage/recovery test, a production authorization test, a retention/deletion audit, or a two-session browser test.

## Source of truth

- `backend/app/services/project_store.py`
- `backend/app/routes/briefs.py`
- `backend/tests/test_project_store.py`
- `backend/tests/test_brief_routes.py`

Correct this document whenever the storage implementation changes. Do not infer a retention guarantee or compliance status from the presence of a delete endpoint.
