# BriefLens

BriefLens turns informal client project requests into structured, reviewable project briefs. It uses AI-assisted extraction alongside deterministic checks so teams can inspect source evidence, identify missing decisions and prepare clarification questions before agreeing on scope.

> **Human review is required.** A matching source quote confirms that wording appears in the request; it does not prove that the wording was interpreted correctly.

## Features

- Analyse a pasted project request.
- Classify supported requests as website, mobile app or general software.
- Extract requirements with Confirmed or Unclear status and source quotes.
- Verify whether each returned quote appears in the original request.
- Detect missing checklist fields and critical blockers.
- Generate follow-up questions linked to unresolved fields.
- Review deliverables and edit the generated project brief.
- Copy the brief, checklist and questions separately.
- Save projects to server-side persistent storage and reopen them from the current browser workspace.
- Keep a browser-local workspace index/cache for saved project references.
- Reconcile client replies against open gaps and record version snapshots.
- Browse and restore earlier project versions.
- Export the saved project, including the latest edits and client replies, as a PDF.

## Live application

Production frontend: https://brief-lens-nine.vercel.app

Production backend: https://brief-lens-api-625x.onrender.com

The live frontend and backend have been exercised together. On 8 December 2026, the mobile-app regression request explicitly stating that budget and authentication were “not yet decided” returned both fields as **Unclear**, kept them in the open decisions as **TBC**, and preserved the source quote. This verifies that specific production regression scenario; it is not a complete independent audit of every project type or failure mode. See [Testing](docs/testing.md) for the evidence and limitations.

## Technology stack

- Frontend: React 19 and Vite
- Backend: Python, FastAPI and Pydantic
- AI providers: Google Gemini (primary, with a second Gemini model as same-provider fallback) and optional Groq (independent fallback when configured)
- Frontend hosting: Vercel
- Backend hosting: Render

The actual implementation uses Gemini and optional Groq; the Round 1 proposal named Claude and OpenAI. The provider change should be disclosed in the submission. Do not describe Groq as active in production unless its production environment configuration is confirmed.

## Repository structure

```text
frontend/       React + Vite application
backend/
  app/
    routes/     FastAPI endpoints
    schemas/    Pydantic request/response models
    services/   AI analysis pipeline
    rules/      Project classification, gaps, blockers and questions
    validator/  Source quote verification
    checklists/ Project-type checklist JSON files
  tests/        Backend automated tests
docs/           Architecture, testing, evaluation, demo and issue log
```

## Local setup

### Backend

From the repository root:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create `backend/.env` and set the Gemini API key. To enable the independent Groq fallback, also add a Groq key:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_configured_gemini_model
GEMINI_FALLBACK_MODEL=your_configured_fallback_model
# Optional independent provider fallback (Groq)
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_configured_groq_model
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Run the API:

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Health check: `/health`.

### Frontend

In a second terminal:

```powershell
cd frontend
npm.cmd install
```

Create `frontend/.env.local`:

```dotenv
VITE_API_URL=http://127.0.0.1:8000
```

Start Vite:

```powershell
npm.cmd run dev
```

Open the local URL printed by Vite (normally `http://localhost:5173`).

## Saved projects and API

Saved projects are stored by the backend. When `DATABASE_URL` is configured, the storage layer uses PostgreSQL (Neon in the hosted deployment); without it, local development uses SQLite. The browser keeps workspace state and saved-project references in `localStorage`, including the project ID and access token needed to reopen that project from the same browser profile. This browser-local data is not itself the authoritative project database. Keep access to the browser profile private because the project access token is stored there.

The project API currently provides:

| Method | Route | Purpose |
|---|---|---|
| `POST` | `/api/briefs` | Create a saved project and return its access token |
| `GET` | `/api/briefs/{project_id}` | Retrieve a saved project |
| `PATCH` | `/api/briefs/{project_id}` | Update a saved project and create a version |
| `DELETE` | `/api/briefs/{project_id}` | Delete a saved project |
| `POST` | `/api/briefs/{project_id}/reconcile` | Apply a client answer to a still-open linked gap |
| `GET` | `/api/briefs/{project_id}/versions` | List saved versions |
| `POST` | `/api/briefs/{project_id}/restore` | Restore a prior version |
| `GET` | `/api/briefs/{project_id}/export` | Export the saved project as PDF |

Project retrieval, update, deletion, reconciliation, version listing/restoration and PDF export require the `X-Project-Token` header. The backend stores a hash of this token rather than the raw token. A project token is a bearer credential: anyone who obtains it may be able to access that project. The application does not currently describe multi-user accounts or role-based access control.

### `POST /api/briefs/analyze`

Request:

```json
{
  "original_request": "Build a 3-page portfolio website with a contact form."
}
```

The API validates the request and returns structured analysis including the original request, requirements, missing fields, critical blockers, deliverables, client questions, project details and an editable brief. Check the current Pydantic schema for the exact response contract and validation limits.

### Health endpoints

- `GET /` — API welcome/status response
- `GET /health` — health status

## Tests

From the backend directory:

```powershell
.\venv\Scripts\python.exe -m pytest
```

The latest **confirmed candidate application-code CI** is GitHub Actions run #566 (`49255823830`) on 14 December 2026, commit `93107ee1d2f5c8aff7794a61892013659f2d79eb1935f3bf365c968eb34c698e`: **307 backend tests passed with 1 deprecation warning; frontend tests, ESLint and the Vite production build passed**. This validates that exact application-code and evidence-register SHA; subsequent documentation-only commits trigger their own workflow runs. The candidate Render backend is also confirmed live on that SHA, but this does not establish the complete browser acceptance journey or production readiness. Earlier PostgreSQL 16 CI runs exercised save/reopen/edit/history/restore/PDF, reply reconciliation, stale-write concurrency and project-token isolation. The SCV3 benchmark defines 38 candidate cases. The runner invokes available deterministic detectors for all 38 to produce diagnostic outputs, but only 12 explicitly supported cases are scored; 26 remain diagnostic-only/unsupported. Unsupported cases are not passes. This is a tuned diagnostic retest, not an unbiased holdout or broad semantic-accuracy claim. Candidate labels still require independent adjudication. The BL-06 evaluator now separates reviewer-adjudicated semantic quote support from literal substring presence and calculates case-field gap coverage, but no final quality score exists until the reviewer templates are completed. The frontend includes keyboard skip navigation and source-level accessibility regression tests; manual keyboard, screen-reader, mobile and contrast checks remain release gates. Do not infer that the currently deployed production or candidate preview runs this latest branch commit: exact Vercel/Render SHAs and live end-to-end acceptance remain separate release gates. See [docs/round3-e01-e18-test-evidence-register.md](docs/round3-e01-e18-test-evidence-register.md), [docs/testing.md](docs/testing.md) and the workflow links for run identities and limitations. A separate production regression check reported on 8 December confirmed that explicitly undecided mobile-app budget and authentication requirements were classified as **Unclear** and remained **TBC**; that check is a bounded manual observation, not a full production audit.

## Environment variables

| Variable | Used by | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Backend | Secret key for Gemini; keep server-side |
| `GEMINI_MODEL` | Backend | Primary Gemini model |
| `GEMINI_FALLBACK_MODEL` | Backend | Alternate Gemini model |
| `GROQ_API_KEY` | Backend | Optional secret key enabling independent Groq fallback |
| `GROQ_MODEL` | Backend | Groq chat model |
| `FRONTEND_ORIGINS` | Backend | Comma-separated allowed browser origins |
| `VITE_API_URL` | Frontend | Base URL of the FastAPI backend |

Never commit actual API keys or environment files. Variables prefixed with `VITE_` are exposed to browser code and must never contain secrets.

## Privacy and responsible use

Pasted request text is sent to Gemini for primary analysis and may be sent to Groq if the independent fallback is configured and invoked. The backend stores saved project payloads in PostgreSQL when `DATABASE_URL` is configured (Neon in the hosted deployment), or SQLite for local development without that setting. The browser also stores workspace state and saved-project references, including the project access token, in `localStorage`. Server-side project data is therefore not limited to the browser, but reopening a project from the UI currently depends on the saved reference/token in that browser profile. Anyone with access to that browser profile may be able to use the stored token to access the project. Keep the browser profile private and do not share project tokens. Do not use shared/public browser profiles for confidential work, and do not paste unnecessary confidential, personal or sensitive information. Do not assume provider retention or deletion behaviour from this application. Review generated output with the client before sharing or treating it as an agreed specification.

## Known limitations

- Literal quote matching checks phrase presence, not semantic correctness.
- Vague-language and exclusion detection use deterministic patterns and may miss paraphrases or context.
- Project classification and checklist selection support only the implemented categories and patterns.
- Contradiction detection is not a complete semantic capability; ambiguous or conflicting requests require human review.
- AI output can be incomplete or incorrect. Missing information should remain TBC until confirmed.
- A completeness score measures checklist information coverage, not project success or semantic correctness; critical blockers must be reviewed separately.
- Passing automated tests does not establish production accuracy across all possible requests.

## Project documentation

- [Architecture](docs/architecture.md)
- [API reference](docs/api-reference.md)
- [Project storage and data lifecycle](docs/data-storage.md)
- [Consent-based usability walkthrough template](docs/usability-walkthrough-template.md)
- [Testing record and labelled evaluation results](docs/testing.md)
- [Evaluation case definitions and metric formulas](docs/evaluation-set.md)
- [Demo script](docs/demo-script.md)
- [Issue and submission-evidence log](docs/bug-log.md)
- [Round 3 completion guide and step-by-step checklist](docs/round3-completion-guide.md)
- [Round 3 measured evaluation evidence](docs/round3-evaluation-evidence.md)
- [Round 3 implementation and evidence audit (14 December 2026)](docs/round3-implementation-audit-2026-12-14.md)
- [Team contributions and disclosure status](docs/contributions.md)

## Contribution and disclosure

BriefLens was developed by the Techno Titans project team. Record each member's actual code, testing, design and documentation contributions in the submission materials; planned assignments are not proof of completed work. Disclose Gemini, Groq when configured/used, Vercel, Render, frameworks, libraries and material AI assistance according to the hackathon rules.
