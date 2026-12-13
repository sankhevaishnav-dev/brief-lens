# BriefLens architecture

## System overview

```mermaid
flowchart TD
  A[User pastes project request] --> B[React + Vite frontend]
  B -->|POST /api/briefs/analyze| C[FastAPI route]
  C --> D[Pydantic request validation]
  D --> E[Project type detection]
  E --> F[Load matching JSON checklist]
  F --> G[Gemini analysis service with optional Groq fallback]
  G --> H[Pydantic response validation]
  H --> I[Exact quote verification]
  I --> J[Deterministic gap and exclusion checks]
  J --> K[Vague term and blocker checks]
  K --> L[Project-aware question generation]
  L --> M[Structured response]
  M --> B
  B --> N[Human review, edit and copy]
```

## Components

### Frontend

The React application accepts the original client request and calls the FastAPI analysis endpoint. The report presents source wording, requirement status, quote-verification status, missing fields, blockers, deliverables and client questions. The brief is editable in the browser; copy actions format the current edited values.

The frontend reads `VITE_API_URL`, a public endpoint configuration value rather than a secret. It keeps the current workspace and saved-project references in browser `localStorage`. Saving creates a server-side project and stores its ID and access token in the browser workspace; reopening retrieves the server-side payload using that token. The browser cache/reference is local to the browser profile, while the saved project payload is stored by the backend. Reopening through the UI currently depends on the browser retaining the project reference and token; this is not a multi-user account or cross-device project-discovery system.

### API and validation

FastAPI exposes `POST /api/briefs/analyze`, root and health endpoints, and project persistence routes: `POST /api/briefs`, token-protected `GET`/`PATCH`/`DELETE /api/briefs/{project_id}`, `POST /api/briefs/{project_id}/reconcile`, `GET /api/briefs/{project_id}/versions`, `POST /api/briefs/{project_id}/restore`, and `GET /api/briefs/{project_id}/export`. Project retrieval and mutations use the `X-Project-Token` bearer header. Pydantic validates the request length and response structure. The analysis route rejects text that does not match the configured project-related vocabulary before calling the AI service.

### Project type and checklists

`detect_project_type` classifies request text into:
- `website`
- `mobile_app`
- `general_software`

The analysis service loads the matching JSON file from `backend/app/checklists`. If the requested checklist file is unavailable, the loader falls back to the general software checklist. Classification is phrase-based; it is not a semantic classifier.

### AI provider chain

The backend uses Google Gemini as the primary provider through the `google-genai` SDK and configured `GEMINI_MODEL` (default `gemini-3.5-flash-lite`). After repeated primary-model HTTP 503 responses, it tries `GEMINI_FALLBACK_MODEL` (default `gemini-3.8-flash`). If that second Gemini model also returns an API error, and `GROQ_API_KEY` is configured, the service calls Groq's OpenAI-compatible chat-completions endpoint using `GROQ_MODEL` (default `openai/gpt-oss-20b`) with JSON-object mode. The Groq key is optional and read server-side. All provider outputs are parsed and validated by the same Pydantic response model, then pass through the same quote verification, checklist gap detection, exclusion, blocker, question-generation and readiness-score rules.

Groq is an independent provider, not a guaranteed free service. Model availability, free-tier access, rate limits and terms can change; the team must create and configure its own key. The project developer has verified the fallback live in the local application: both Gemini models failed, the Groq path ran, the API returned HTTP 200, and the frontend displayed the complete report. The backend is deployed on Render, but the presence and operation of `GROQ_API_KEY` in the production environment have not been independently verified; do not claim production Groq failover was tested.

### Deterministic validation and rules

- Quote verifier checks whether the returned source quote is an exact substring of the original request. Unsupported Confirmed items are downgraded.
- Checklist gap detection marks empty, missing or TBC project detail values as missing.
- Exclusion detection attempts to remove fields/questions explicitly ruled out by the client.
- Vague-term detection flags configured terms such as modern, simple, ASAP and user-friendly.
- Critical blocker detection identifies missing checklist fields marked critical.
- Question generation uses project-specific templates and links questions to missing fields/blockers.

## Deployment

- Frontend: Vercel
- Backend: Render
- AI providers: Google Gemini (primary and secondary models), with optional Groq fallback when configured.

The production frontend is configured through `VITE_API_URL`. The backend uses `FRONTEND_ORIGINS` to configure CORS. Keep Gemini and Groq credentials on the backend only. The production frontend and backend deployment were exercised together in the developer-reported production workflow checks; this does not constitute an independent infrastructure or security audit.

## Data handling, privacy and security

The Round 1 plan calls for data minimisation, disclosure when an external AI service processes request text, server-side API keys, validated inputs/outputs, a defined retention/deletion approach and human control over what is shared. The current implementation and evidence support the following status:

| Area | Current implementation / evidence | Limitation or user guidance |
|---|---|---|
| Primary data source | The user's pasted project request is the source text for extraction. Project-type checklists and question templates are local repository files; the core flow does not require an external project dataset or model training. | Do not add unnecessary personal or confidential details to a request. |
| External AI processing | The backend sends request text to Google Gemini through the `google-genai` SDK. If the configured Gemini attempts fail under the documented fallback conditions and `GROQ_API_KEY` is configured, the backend may send the request to Groq through its OpenAI-compatible API. The frontend discloses both potential providers. | The application does not establish or guarantee either provider's retention, review or training policy. Consult the applicable Google and Groq service terms and settings; do not make a zero-retention claim. |
| API credentials | `GEMINI_API_KEY` is read by the backend; the frontend uses only the public API base URL. | Keep the key in the backend hosting environment and out of source control, browser code and screenshots. |
| Input/output validation | The API enforces request-length validation; the response is parsed and validated against the Pydantic response model before downstream verification/rules. | Validation improves structure and bounds but does not guarantee correct interpretation. Human review remains required. |
| Browser workspace storage | The frontend stores workspace state and saved-project references, including the project access token, in the current browser profile's `localStorage`. | Shared browser profiles may expose the workspace and bearer token to other users of that profile. The browser reference is needed to reopen the project through the current UI. |
| Server-side project persistence | The backend stores project payloads and version snapshots in PostgreSQL when `DATABASE_URL` is configured (Neon in the hosted deployment); local development falls back to SQLite. Token-protected retrieval/update/delete, reconciliation, version listing/restoration and PDF export endpoints are implemented. | The API uses a project-scoped bearer token, not user accounts or role-based access. Protect the browser profile and do not share project tokens. Database backups/retention are governed by the configured database provider; the application does not define a user-facing retention schedule. |
| Transport and access | Production frontend/backend are hosted on Vercel and Render, and the user-reported production site is reached over HTTPS. CORS origins are configured through the backend's `FRONTEND_ORIGINS` environment variable. | Production CORS/network configuration has not been independently captured in the current test evidence. CORS is not authentication or authorization. Saved projects use project-scoped access tokens; there is no per-user account or role-based access layer. |
| Human oversight | Generated output remains reviewable and the brief can be edited before copying or sharing. | An edit is not new source evidence or a client agreement. Review all extracted requirements, quotes, gaps and blockers. |

This table distinguishes implemented controls from planned controls and evidence gaps. It is not a security certification or legal privacy notice.

## Human review

The generated report is a decision-support draft, not a contract or a guaranteed interpretation. Review every requirement and source quote, resolve TBC fields, inspect blockers and edit the brief before sharing it. Pasted text is sent to Gemini for analysis and may be sent to Groq if the configured fallback is used. The frontend also retains workspace data in browser `localStorage`; users should avoid unnecessary sensitive or confidential content, especially on shared devices.

## Known architecture limitations

- Exact substring verification proves phrase presence only, not semantic entailment.
- Project-type detection is based on phrase matching and can misclassify ambiguous requests.
- Vague-term and exclusion rules are pattern-based and do not cover every phrasing/context.
- The application does not implement comprehensive contradiction resolution.
- Gemini generation currently requests JSON MIME output and supplies a detailed JSON structure in the prompt. The returned text is validated with Pydantic `BriefAnalysisResponse.model_validate_json`; the Gemini call does not pass the Pydantic model as a provider-side structured response schema. The dynamic `project_details` dictionary remains string-valued, with project-specific keys supplied by the selected checklist.
- Quote verification is performed in the analysis service before the response is returned; the route currently does not make a second verification call.
- The service retries selected transient Gemini errors and attempts the configured second Gemini model after repeated primary-model HTTP 503 responses. If that second Gemini model also returns an API error, an optional Groq fallback is attempted when `GROQ_API_KEY` is configured. Groq is a separate provider and uses the OpenAI-compatible chat-completions endpoint with JSON-object mode. Its output is validated by the same Pydantic model and deterministic post-processing pipeline. The Groq integration is covered by mocked regression tests and has passed a developer-reported live local end-to-end fallback test with a real Groq key. Production Render deployment is live and the production mobile-app regression scenario was manually re-tested on 8 December 2026. Production Groq credentials/failover remain unverified; the local Groq fallback test must not be presented as a production failover test. The API maps retryable upstream availability errors to HTTP 503 with `Retry-After: 30` and a user-safe message.
