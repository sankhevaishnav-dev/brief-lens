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

## Live application

Production frontend: https://brief-lens-nine.vercel.app

The deployed frontend and backend must be tested together before relying on the live service. See [Round 3 team work allocation](docs/team-work-allocation.md) for responsibilities assigned from the project plan. See [Testing](docs/testing.md) for the current verification status.

## Technology stack

- Frontend: React 19 and Vite
- Backend: Python, FastAPI and Pydantic
- AI providers: Google Gemini (primary) and optional Groq (independent fallback)
- Frontend hosting: Vercel
- Backend hosting: Render (configured separately)

The current implementation uses Gemini as primary, a second Gemini model as a same-provider fallback, and optional Groq as an independent fallback. The Groq fallback has been exercised successfully through the local BriefLens workflow when both Gemini models were unavailable; production Render configuration and deployment of the latest branch still need separate verification.

## Repository structure

```text
frontend/       React + Vite application
backend/
  app/
    routes/     FastAPI endpoints
    schemas/    Pydantic request/response models
    services/   Gemini analysis pipeline
    rules/      Project classification, gaps, blockers and questions
    validator/  Source quote verification
    checklists/ Project-type checklist JSON files
  tests/        Backend automated tests
docs/           Architecture, testing, evaluation, demo, team allocation and issue log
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
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_FALLBACK_MODEL=gemini-3.8-flash
# Optional independent provider fallback (Groq)
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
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

The request must contain 10–10,000 characters. The response model includes the original request, requirements, missing fields, critical blockers, deliverables, client questions, project details and an editable brief.

### Health endpoints

- `GET /` — API welcome/status response
- `GET /health` — health status

## Tests

From the backend directory:

```powershell
.\venv\Scripts\python.exe -m pytest
```

The project developer most recently reported **104 passed, 1 warning in 0.75s** for the full backend suite on 7 December 2026 (Windows, Python 3.14.8, pytest 9.2.0). The warning is a FastAPI telemetry dependency deprecation warning for `opentelemetry._logs`. This is a locally reported test run, not a production evaluation or a measured quote/gap accuracy score. See [docs/testing.md](docs/testing.md).

## Environment variables

| Variable | Used by | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Backend | Secret key for Gemini; keep server-side |
| `GEMINI_MODEL` | Backend | Primary Gemini model; defaults in the service if omitted |
| `GEMINI_FALLBACK_MODEL` | Backend | Alternate Gemini model attempted after repeated primary-model 503 responses |
| `GROQ_API_KEY` | Backend | Optional secret key enabling independent Groq fallback after both Gemini models fail |
| `GROQ_MODEL` | Backend | Groq chat model; defaults to `openai/gpt-oss-20b` |
| `FRONTEND_ORIGINS` | Backend | Comma-separated allowed browser origins |
| `VITE_API_URL` | Frontend | Base URL of the FastAPI backend |

Never commit actual API keys or environment files. Variables prefixed with `VITE_` are exposed to browser code and must never contain secrets.

## Privacy and responsible use

Pasted request text is sent to Gemini for primary analysis and may be sent to Groq if both configured Gemini models fail and `GROQ_API_KEY` is set. The frontend also saves the current draft, generated result, edited brief, deliverable checkboxes, theme and saved projects in this browser's `localStorage`; this is browser-local persistence, not a server-side account or cloud-sync feature. Anyone with access to the same browser profile may be able to view that stored workspace. Do not use shared/public browser profiles for confidential work, and do not paste unnecessary confidential, personal or sensitive information. Do not assume provider retention or deletion behaviour from this application. Review the generated output with the client before sharing or treating it as an agreed specification.

## Known limitations

- Literal quote matching checks phrase presence, not semantic correctness.
- Vague-language and exclusion detection use deterministic patterns and may miss paraphrases or context.
- Project classification uses phrase matching and supports only the implemented checklist categories.
- Contradiction detection is not a complete semantic capability; ambiguous or conflicting requests require human review.
- AI output can be incomplete or incorrect. Missing information should remain TBC until confirmed.
- Live end-to-end verification, labelled evaluation metrics and judge-accessible deployment checks must be recorded separately; passing unit tests alone do not establish these.

## Project documentation

- [Architecture](docs/architecture.md)
- [Testing record and labelled evaluation results](docs/testing.md)
- [Evaluation case definitions and metric formulas](docs/evaluation-set.md)
- [Demo script](docs/demo-script.md)
- [Issue and submission-evidence log](docs/bug-log.md)

## Contribution and disclosure

BriefLens was developed by the project team. Record each member's actual code, testing, design and documentation contributions in the submission materials; do not treat planned assignments as evidence of completed work. Disclose Gemini, Vercel, Render, frameworks, libraries and material AI assistance according to the hackathon rules.
