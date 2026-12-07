# BriefLens architecture

## System overview

```mermaid
flowchart TD
  A[User pastes project request] --> B[React + Vite frontend]
  B -->|POST /api/briefs/analyze| C[FastAPI route]
  C --> D[Pydantic request validation]
  D --> E[Project type detection]
  E --> F[Load matching JSON checklist]
  F --> G[Gemini analysis service]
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

The frontend reads `VITE_API_URL`. This is a public endpoint configuration value, not a secret. It persists the current draft and saved projects in browser `localStorage` (including the original request, generated analysis, edited brief and deliverable completion state). This is local to the browser profile; there is no server-side project database or cross-device sync in this implementation. Users of a shared browser profile may be able to access that stored content.

### API and validation

FastAPI exposes `POST /api/briefs/analyze`, plus root and health endpoints. Pydantic validates the request length and response structure. The request route rejects text that does not match the configured project-related vocabulary before calling the AI service.

### Project type and checklists

`detect_project_type` classifies request text into:
- `website`
- `mobile_app`
- `general_software`

The analysis service loads the matching JSON file from `backend/app/checklists`. If the requested checklist file is unavailable, the loader falls back to the general software checklist. Classification is phrase-based; it is not a semantic classifier.

### Gemini analysis

The backend uses the Google `google-genai` SDK and the configured `GEMINI_MODEL` (the service default is `gemini-3.5-flash-lite`). `GEMINI_API_KEY` is read server-side. Gemini is asked to return structured JSON, which is parsed and validated by the Pydantic response model.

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
- AI provider: Google Gemini

The production frontend is configured through `VITE_API_URL`. The backend uses `FRONTEND_ORIGINS` to configure CORS. Keep Gemini credentials on the backend only.

## Human review

The generated report is a decision-support draft, not a contract or a guaranteed interpretation. Review every requirement and source quote, resolve TBC fields, inspect blockers and edit the brief before sharing it. Pasted text is sent to Gemini for analysis and the frontend also retains workspace data in browser `localStorage`; users should avoid unnecessary sensitive or confidential content, especially on shared devices.

## Known architecture limitations

- Exact substring verification proves phrase presence only, not semantic entailment.
- Project-type detection is based on phrase matching and can misclassify ambiguous requests.
- Vague-term and exclusion rules are pattern-based and do not cover every phrasing/context.
- The application does not implement comprehensive contradiction resolution.
- Gemini generation now receives the Pydantic `BriefAnalysisResponse` model as its structured response schema, in addition to JSON MIME output. The dynamic `project_details` dictionary remains string-valued; the prompt supplies the project-specific checklist keys. This change requires a fresh local test run against the configured Gemini model.
- Quote verification is performed in the analysis service before the response is returned; the route currently does not make a second verification call.
- The reviewed implementation retries selected transient Gemini server/rate-limit errors, but provider fallback to a different model/provider is not evidenced.
