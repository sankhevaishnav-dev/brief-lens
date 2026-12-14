# BriefLens API reference

This reference reflects the FastAPI routes and Pydantic request models in the Round 3 candidate source. It is not a guarantee that every route has been exercised against production. The interactive OpenAPI document is exposed by FastAPI at `/docs` when enabled by the deployed app.

## Base URL

- Local development: `http://127.0.0.1:8000`
- Candidate backend: `https://brief-lens-candidate-api.onrender.com`
- Production backend: `https://brief-lens-api-625x.onrender.com`

Use the candidate URL for candidate testing only. Do not send real client data to a test environment unless authorized.

## Analysis

### `POST /api/briefs/analyze`

Request:

```json
{
  "original_request": "Build a 3-page portfolio website with a contact form."
}
```

Validation:
- `original_request` is trimmed and must contain 10–10,000 characters.
- Text without a configured project-related term is rejected before the AI provider is called.

Response fields:
- `original_request`
- `project_type`: `website`, `mobile_app`, or `general_software`
- `requirements[]`: `text`, `status` (`Confirmed` or `Unclear`), `source_quote`, `verification_status` (`quote_found` or `quote_not_found`), and `reason`
- `missing_fields[]`: `field`, `value` (defaults to `TBC`), and `priority`
- `critical_blockers[]`
- `deliverables[]`: `item` and `desc`
- `client_questions[]`: `question`, `priority`, and `linked_gap`
- `project_details` and `brief` (string-valued maps)
- `readiness_score` (derived information-completeness data)

The source-quote check is literal substring presence. It does not establish semantic entailment or correct interpretation.

## Saved projects

All project routes below are under `/api/briefs`.

| Method | Route | Request / headers | Success |
|---|---|---|---|
| `POST` | `/api/briefs` | JSON `{"data": {...}}` | `201`; returns project ID, one-time access token, version and saved data |
| `GET` | `/api/briefs/{project_id}` | `X-Project-Token` header | `200`; saved project and current version |
| `PATCH` | `/api/briefs/{project_id}` | `X-Project-Token`; JSON `{"data": {...}, "expected_version": 1}` | `200`; saved project and incremented version |
| `POST` | `/api/briefs/{project_id}/reconcile` | `X-Project-Token`; client-answer JSON below | `200`; updated project plus before/after reconciliation |
| `GET` | `/api/briefs/{project_id}/versions` | `X-Project-Token` | `200`; `{"versions": [...]}` |
| `POST` | `/api/briefs/{project_id}/restore` | `X-Project-Token`; JSON `{"version": 1}` | `200`; restored project as a new version |
| `GET` | `/api/briefs/{project_id}/export` | `X-Project-Token` | `200`; PDF attachment |
| `DELETE` | `/api/briefs/{project_id}` | `X-Project-Token` | `204`; project and version history deleted |

### Client answer reconciliation request

```json
{
  "linked_gap": "Payment method",
  "question": "Which payment method should the website support?",
  "answer": "The client selected card payments."
}
```

- `linked_gap`: 1–120 characters.
- `question`: 1–1,000 characters.
- `answer`: 1–5,000 characters.
- The linked gap must still be open. If it is no longer open, the route returns `409`.
- Reconciliation updates the linked brief field, removes that gap from the open list, marks matching questions answered, recalculates blockers/readiness, records the before/after answer, and saves a new project version.
- The operation uses the current project version as its expected version, so a concurrent write is rejected rather than silently overwriting it.

## Authentication and error behavior

Project routes use the `X-Project-Token` header. The token is returned when a project is created and is a bearer credential; protect it like a password. The server stores a SHA-256 hash rather than the raw token. There are no user accounts or role-based permissions.

| Status | Meaning in the current implementation |
|---|---|
| `404` | Project not found or token invalid; restore also uses 404 when the requested version is absent |
| `409` | Stale project version or reconciliation gap no longer open |
| `422` | Request validation failure or unrelated analysis input |
| `500` | PDF generation failed |
| `502` | Unexpected analysis/provider response failure |
| `503` | Retryable provider availability or project storage failure; a `Retry-After` header is included |

The API intentionally returns generic error messages for unexpected failures and avoids returning raw internal exception details.

## Health

- `GET /` — welcome/status JSON.
- `GET /health` — initializes/checks the configured storage and returns healthy status when available; returns `503` if storage initialization fails.

## Source of truth

- Request and response models: `backend/app/schemas/brief.py`
- Routes and status handling: `backend/app/routes/briefs.py`
- Storage: `backend/app/services/project_store.py`
- PDF export: `backend/app/services/pdf_export.py`

If this reference conflicts with the source code, the source code is authoritative and this document must be corrected.
