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

The frontend reads `VITE_API_URL`. This is a public endpoint configuration value, not a secret. It persists the active draft and saved-project library in browser `localStorage`. The Round 3 branch connects explicit save/open/delete actions to the token-protected SQLite APIs; unsaved edits remain browser-local until the user saves again. The returned bearer token is retained with the local project record so the same browser profile can retrieve, update and delete the server copy.

### API and validation

FastAPI exposes `POST /api/briefs/analyze`, project save/retrieve/update/version/restore/delete routes under `/api/briefs`, plus root and health endpoints. Pydantic validates analysis requests and project payload shapes. The analysis route rejects text that does not match the configured project-related vocabulary before calling the AI service.

### Project type and checklists

`detect_project_type` classifies request text into:
- `website`
- `mobile_app`
- `general_software`
- `ecommerce`, `restaurant_booking`, `fitness_booking`, `inventory_management`
- `dashboard`, `api`, `portal`, `desktop_app`

The analysis service loads the matching JSON file from `backend/app/checklists` and validates its type, unique field names, labels and critical flags before calling the AI provider. If the requested checklist file is unavailable, the loader falls back to the general software checklist. Classification is phrase-based; it is not a semantic classifier.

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
| Browser workspace storage | The current draft, analysis, edited brief, deliverable state and saved projects are stored in the current browser profile's `localStorage`. | There is no server-side project database or cross-device sync. Shared browser profiles may expose stored content to other users of that profile. The application does not document an automatic expiry/retention period. Clear the browser site's local storage to remove locally retained workspace data. |
| Server-side retention | The inspected application flow has no project retrieval/update/export database endpoints; the optional persistence endpoints in the Round 1 plan are not part of this implementation. | Do not imply that a server-side retention/deletion workflow exists. Provider-side handling is separate and governed by provider terms. |
| Transport and access | Production frontend/backend are hosted on Vercel and Render, and the user-reported production site is reached over HTTPS. CORS origins are configured through the backend's `FRONTEND_ORIGINS` environment variable. | Production CORS/network configuration has not been independently captured in the current test evidence. CORS is not authentication or authorization; the API does not provide per-user access control for saved briefs because briefs are not stored server-side. |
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


## Round 3 server-side project persistence (implementation added; verification pending)

The working branch adds `backend/app/services/project_store.py`, using Python's standard-library SQLite driver (no new runtime dependency). It stores a project JSON payload, timestamps, and immutable version snapshots. Each project receives a random access token at creation; only its SHA-256 hash is stored. Reads, updates, history access, restore and deletion require the token in the `X-Project-Token` header. Invalid tokens and unknown IDs share the same not-found response to avoid confirming project existence.

| Method and route | Purpose |
|---|---|
| POST `/api/briefs` | Save a project payload; returns the project ID and one-time access token |
| GET `/api/briefs/{id}` | Retrieve a saved project |
| PATCH `/api/briefs/{id}` | Replace the saved project payload and create a new version |
| GET `/api/briefs/{id}/versions` | List immutable snapshots |
| POST `/api/briefs/{id}/restore` | Restore a snapshot as a new version; prior history is retained |
| DELETE `/api/briefs/{id}` | Delete the project and cascade-delete its version history |

Set `BRIEFLENS_DB_PATH` to an explicit writable SQLite file path in each deployment environment. The default is `brief_lens.db` relative to the backend process working directory. A host's ephemeral filesystem is not durable across redeployments; configure a persistent disk/volume before describing production server-side persistence as durable. The server API unit tests and frontend-to-server workflow have been added but have not yet been run in the project environment. Cross-device access is supported through a user-downloaded private access backup containing the project ID and bearer token, which can be imported on another device. There is no account system or public shareable link; anyone with the backup can access the project. Backup/retention policy and production persistence have not yet been verified. The token is a bearer credential: anyone who obtains it can access that project. The user must retain it securely; the API does not currently provide account login or token rotation.


### Browser token handling

The frontend stores the project bearer token in the same browser-local saved-project record as the project ID. This supports later retrieval and edits from that browser profile, but it means anyone with access to the browser profile or a successful same-origin script injection could potentially obtain the token. Do not use a shared/public browser profile for sensitive briefs. Never place the token in a URL, analytics event or application log. This is a lightweight private-project capability, not a full multi-user account system.


## Round 3 exports and client follow-up

- The report UI now supports a pasted client reply plus manually mapped answers for each open checklist field. Resolved, still-unclear and not-applicable states are recorded with explicit follow-up provenance. These answers do not overwrite the original request or its source quotes. The readiness calculation uses the baseline score and recalculates when answers are applied. Save the project to persist the update and create a version snapshot.
- The saved-project PDF endpoint uses ReportLab and returns a report containing the original request, requirements and source quotes, open decisions, blockers, deliverables, client questions, editable brief, follow-up answers and readiness caveat. It requires the same project bearer token.
- The task export is CSV with task, description, completion state and source request. CSV was selected as a portable format; Round 1 did not prescribe a format.
- Calendar interoperability is provided as a user-triggered `.ics` file export. It only exports a deadline when the brief contains a year-qualified ISO date (`YYYY-MM-DD`); relative or yearless dates are deliberately not guessed. The user imports the file into their calendar. This is a file-based integration, not a direct calendar account connection.
- A print stylesheet provides an A4-friendly report layout.

These workflows are newly added on the working branch and require local lint/build, backend test, API, browser and production persistence verification before they can be called release-ready.


### Domain-specific templates

The Round 3 branch adds dedicated JSON templates for e-commerce, restaurant reservations, fitness/class booking, inventory management, analytics dashboards, APIs, client/customer portals and desktop applications. Mobile apps and ordinary websites retain their existing templates. Each template supplies its own project-detail fields to the structured AI response schema; deterministic applicability checks prevent fitness and inventory-specific questions from appearing for unrelated projects. The selected category is returned in the analysis response and shown in the report. The template files and classification rules have tests added, but those tests still require execution.


### Cross-device transfer

The workspace can export a small JSON access backup and import it on another device. The backup contains the project ID and bearer token, not a public URL. Treat the file like a password: send it only through a secure channel, delete unneeded copies and do not attach it to public issues or submissions. Import requires the backend database to be reachable and durable. There is no account recovery if the user loses the token.


### Deadline evidence safeguards

Relative deadlines (for example, "next month"), conflicting explicit dates, and explicit day/month dates without a year are kept unresolved. The backend clears the extracted deadline so the selected checklist returns it as TBC; yearless date requirements are downgraded to Unclear with the original source phrase retained. Calendar export independently requires a Confirmed requirement with a verified source quote containing a year-qualified date.


### Conflict detection improvements

The deterministic rules now cover explicit payment-policy contradictions, explicit deadline conflicts, and a bounded vocabulary of feature-scope reversals (contact form, blog, search, login/authentication, notifications, booking, delivery, pickup, admin dashboard and multiple languages). Same-request contradictions are downgraded to Unclear with both exact source sentences retained; follow-up reversals are returned by the reconciliation API and the UI keeps the affected requirement unresolved. This is deliberately not described as general semantic contradiction detection: ambiguous wording outside the supported patterns still requires human review.
