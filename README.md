# BriefLens

BriefLens turns informal client project requests into structured, reviewable project briefs. It uses AI-assisted extraction alongside deterministic checks so teams can inspect source evidence, identify missing decisions and prepare clarification questions before agreeing on scope.

> **Human review is required.** A matching source quote confirms that wording appears in the request; it does not prove that the wording was interpreted correctly.

## Features

- Analyse a pasted project request.
- Classify requests into website, mobile app, general software, e-commerce, restaurant booking, fitness booking, inventory management, dashboard, API, portal and desktop-app templates.
- Extract requirements with Confirmed or Unclear status and source quotes.
- Verify whether each returned quote appears in the original request.
- Detect missing checklist fields and critical blockers.
- Generate follow-up questions linked to unresolved fields.
- Review deliverables and edit the generated project brief.
- Copy the brief, checklist and questions separately.
- Save projects to Neon PostgreSQL in hosted environments (or local SQLite during development) with token-protected retrieval, editing, version history, restore and deletion.
- Transfer a private project access backup between devices.
- Paste client replies back, map answers to open decisions and recalculate readiness without overwriting original-request evidence.
- Detect supported payment-policy and explicit-deadline conflicts between original requests and client follow-ups.
- Export evidence-backed PDF reports, CSV task lists, print-friendly reports and calendar `.ics` files from verified year-qualified deadline quotes.

## Live application

Production frontend: https://brief-lens-nine.vercel.app

Production backend: https://brief-lens-api.onrender.com

The live frontend and backend have been exercised together. On 8 December 2026, the mobile-app regression request explicitly stating that budget and authentication were “not yet decided” returned both fields as **Unclear**, kept them in the open decisions as **TBC**, and preserved the source quote. This verifies that specific production regression scenario; it is not a complete independent audit of every project type or failure mode. See [Testing](docs/testing.md) for the evidence and limitations.

## Technology stack

- Frontend: React 19 and Vite
- Backend: Python, FastAPI and Pydantic
- Persistence and export: Neon PostgreSQL (hosted), SQLite (local development) and ReportLab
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
    services/   AI analysis, PostgreSQL/SQLite project store and PDF export
    rules/      Project classification, gaps, blockers and questions
    validator/  Source quote verification
    checklists/ Project-type checklist JSON files (11 supported categories)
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

## API

### `POST /api/briefs/analyze`

Request:

```json
{
  "original_request": "Build a 3-page portfolio website with a contact form."
}
```

The API validates the request and returns structured analysis including the original request, requirements, missing fields, critical blockers, deliverables, client questions, project details and an editable brief. Check the current Pydantic schema for the exact response contract and validation limits.

### Project storage and export

- `POST /api/briefs` — save a JSON project payload; returns a project ID and one-time bearer token.
- `GET /api/briefs/{id}` — retrieve a project using `X-Project-Token`.
- `PATCH /api/briefs/{id}` — save an edited project and create a new version.
- `GET /api/briefs/{id}/versions` — list version snapshots.
- `POST /api/briefs/{id}/restore` — restore a snapshot as a new version.
- `DELETE /api/briefs/{id}` — delete the project and its snapshots.
- `GET /api/briefs/{id}/export` — generate a PDF report using the project token.
- `POST /api/briefs/reconcile` — detect supported payment-policy and explicit-deadline conflicts in a pasted follow-up reply.

The bearer token is a password-equivalent credential. The browser stores it with the saved project; the private JSON backup allows a user to transfer project access to another device. Anyone who obtains the token or backup can access that project. There is no account login, token recovery or public share link.

### Health endpoints

- `GET /` — API welcome/status response
- `GET /health` — health status

## Tests

From the backend directory:

```powershell
.\venv\Scripts\python.exe -m pytest
```

The latest Round 3 GitHub Actions verification on 8 December 2026 completed with **176 backend tests passed and 1 deprecation warning**; frontend ESLint and the production build also passed. See [the CI run](https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/48033684348) and `docs/testing.md`. This is CI verification on Ubuntu/Python 3.12 and Node 22; local Windows and production smoke tests remain required. A separate live production regression check on 8 December confirmed that explicitly undecided mobile-app budget and authentication requirements are classified as **Unclear** and remain **TBC**. These are developer-reported results, not an independent audit or a complete accuracy benchmark. See [docs/testing.md](docs/testing.md) for the test record and evidence limitations.

## Environment variables

| Variable | Used by | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Backend | Secret key for Gemini; keep server-side |
| `GEMINI_MODEL` | Backend | Primary Gemini model |
| `GEMINI_FALLBACK_MODEL` | Backend | Alternate Gemini model |
| `GROQ_API_KEY` | Backend | Optional secret key enabling independent Groq fallback |
| `GROQ_MODEL` | Backend | Groq chat model |
| `FRONTEND_ORIGINS` | Backend | Comma-separated allowed browser origins |
| `DATABASE_URL` | Backend | PostgreSQL connection string (Neon in hosted environments); keep it server-side and require TLS |\n| `BRIEFLENS_DB_PATH` | Backend | Optional local SQLite file path; used only when `DATABASE_URL` is unset |
| `VITE_API_URL` | Frontend | Base URL of the FastAPI backend |

Never commit actual API keys or environment files. Variables prefixed with `VITE_` are exposed to browser code and must never contain secrets.

## Privacy and responsible use

Pasted request text is sent to Gemini for primary analysis and may be sent to Groq if the independent fallback is configured and invoked. The frontend saves drafts and private project access tokens in this browser's `localStorage`. Saved project payloads are stored in PostgreSQL when `DATABASE_URL` is configured. Without it, the backend uses local SQLite for development; that file is not durable on Render's ephemeral free filesystem. A private JSON backup transfers the bearer token between devices, so anyone who obtains it can access the project. There is no account login, token rotation or recovery. Do not use shared/public browser profiles for confidential work, and do not paste unnecessary confidential, personal or sensitive information. Do not assume provider retention or deletion behaviour from this application. Review generated output with the client before sharing or treating it as an agreed specification.

## Known limitations

- Literal quote matching checks phrase presence, not semantic correctness.
- Vague-language and exclusion detection use deterministic patterns and may miss paraphrases or context.
- Project classification uses phrase-based rules for the listed categories and may misclassify ambiguous requests.
- Follow-up conflict reconciliation currently covers explicit payment-policy and year-qualified deadline conflicts, not every semantic contradiction.
- Calendar export only uses a year-qualified date in a Confirmed requirement with a verified source quote.
- Hosted server-side persistence requires a free external PostgreSQL database configured through `DATABASE_URL`; verify database availability and export backups. Local SQLite is not durable on Render's free ephemeral filesystem.
- Contradiction detection is not a complete semantic capability; ambiguous or conflicting requests require human review.
- AI output can be incomplete or incorrect. Missing information should remain TBC until confirmed.
- A completeness score measures checklist information coverage, not project success or semantic correctness; critical blockers must be reviewed separately.
- Passing automated tests does not establish production accuracy across all possible requests.

## Project documentation

- [Architecture](docs/architecture.md)
- [Testing record and labelled evaluation results](docs/testing.md)
- [Evaluation case definitions and metric formulas](docs/evaluation-set.md)
- [Demo script](docs/demo-script.md)
- [Issue and submission-evidence log](docs/bug-log.md)

## Contribution and disclosure

BriefLens was developed by the Techno Titans project team. Record each member's actual code, testing, design and documentation contributions in the submission materials; planned assignments are not proof of completed work. Disclose Gemini, Groq when configured/used, Vercel, Render, frameworks, libraries and material AI assistance according to the hackathon rules.


## Round 2 quality plan

See [the Round 2 win-focused improvement plan](docs/round2-win-priority-plan.md) for the next accuracy, gap-coverage, usability, reliability and evaluation priorities. The full implementation/status tracker is [docs/round3-feature-inventory.md](docs/round3-feature-inventory.md).
