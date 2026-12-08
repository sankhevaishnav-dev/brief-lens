# BriefLens

BriefLens turns an informal client project request into a clear, evidence-backed draft brief. It helps freelancers and small teams identify what the client explicitly requested, what remains unclear, and what must be decided before work begins.

> **Human review is required.** A matching source quote confirms that wording appears in the request; it does not prove that the wording was interpreted correctly.

## Round 2 scope

This branch is deliberately limited to the Round 2 build requirements and the P0/P1 priorities in the Round 2 task plan. Future-scope and stretch additions are not included.

### Core workflow

- Paste one original client request and retain its wording alongside the analysis.
- Extract explicit requirements, deliverables, constraints, dates and responsibilities.
- Classify requirements as **Confirmed** or **Unclear**, with source quotes and reasons.
- Verify that quoted wording appears in the original request.
- Flag vague wording such as “modern”, “simple” and “ASAP”.
- Detect missing decisions with deterministic checklist rules and show unresolved values as **TBC**.
- Identify critical blockers and preserve explicit exclusions/negation.
- Generate prioritised questions linked to unresolved fields.
- Review deliverables in an interactive checklist.
- Edit the generated brief and copy the brief, checklist and client questions.

### Explicitly out of this Round 2 build

The following items were labelled Later/Stretch, future scope, or P2-only-if-time in the source plan and are intentionally excluded from this focused build:

- Client reply form, answer mapping and follow-up reconciliation
- Version history, restore and cross-device backup/import
- SQLite project persistence and saved-project library
- Additional domain-specific templates beyond website, mobile app and general software
- Readiness/completeness score
- PDF export, CSV task export and calendar-file export
- Advanced contradiction detection beyond basic Unclear/human-review handling
- Direct third-party integrations

These can be reconsidered for a later round. They are not represented as Round 2 deliverables.

## Live application

Production frontend: https://brief-lens-nine.vercel.app

Production backend: https://brief-lens-api.onrender.com

The live links may still serve the previously deployed build. The round2-core-only branch is a scope-reduction branch and is not deployed automatically. Verify the deployed version before presenting it as this branch's build.

## Technology stack

- Frontend: React 19 and Vite
- Backend: Python, FastAPI and Pydantic
- AI providers: Google Gemini (primary, with a second Gemini model as same-provider fallback) and optional Groq fallback when configured
- Frontend hosting: Vercel
- Backend hosting: Render

The actual implementation uses Gemini and optional Groq; the Round 1 proposal named Claude and OpenAI. Disclose the provider change. Do not describe Groq as active in production unless its production configuration is confirmed.

## Repository structure

```text
frontend/       React + Vite application
backend/
  app/
    routes/     FastAPI analysis endpoint
    schemas/    Pydantic request/response models
    services/   AI analysis
    rules/      Project classification, gaps, blockers and questions
    validator/  Source quote verification
    checklists/ Website, mobile-app and general-software checklists
  tests/        Backend automated tests
docs/           Architecture, testing, demo and issue log
```

## Local setup

### Backend

From the repository root:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create backend/.env and set the Gemini API key. To enable the independent Groq fallback, also add a Groq key:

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

The API is available at http://127.0.0.1:8000. Health check: /health.

### Frontend

In a second terminal:

```powershell
cd frontend
npm.cmd install
```

Create frontend/.env.local:

```dotenv
VITE_API_URL=http://127.0.0.1:8000
```

Start Vite:

```powershell
npm.cmd run dev
```

Open the local URL printed by Vite (normally http://localhost:5173).

## API

### POST /api/briefs/analyze

Request:

```json
{ "original_request": "Build a 3-page portfolio website with a contact form." }
```

The API validates the request and returns structured analysis including the original request, project category, requirements, missing fields, critical blockers, deliverables, client questions, project details and an editable brief.

### Health endpoints

- GET / — API welcome/status response
- GET /health — health status

## Tests

From the backend directory:

```powershell
.\venv\Scripts\python.exe -m pytest
```

Run frontend checks from the frontend directory:

```powershell
npm.cmd run lint
npm.cmd run build
```

Record the current branch's actual test output and commit SHA before claiming the Round 2 scope reduction is verified. Earlier CI results relate to a different, larger feature branch and are not proof that this branch passes.

## Privacy and responsible use

Pasted request text is sent to Gemini for primary analysis and may be sent to Groq if the independent fallback is configured and invoked. This Round 2 core branch does not save project requests to a BriefLens server-side project database. Avoid pasting unnecessary confidential, personal or sensitive information. Do not assume provider retention or deletion behaviour from this application. Review generated output with the client before sharing or treating it as an agreed specification.

## Known limitations

- Literal quote matching checks phrase presence, not semantic correctness.
- Vague-language and exclusion detection use deterministic patterns and may miss paraphrases or context.
- Project classification uses phrase-based rules for website, mobile app and general software; ambiguous requests may be misclassified.
- AI output can be incomplete or incorrect. Missing information should remain TBC until confirmed.
- Advanced semantic contradiction detection is not included; conflicting or ambiguous wording requires human review.
- Passing automated tests does not establish production accuracy across all possible requests.

## Project documentation

- [Architecture](docs/architecture.md)
- [Testing record](docs/testing.md)
- [Evaluation case definitions and metric formulas](docs/evaluation-set.md)
- [Demo script](docs/demo-script.md)
- [Issue and submission-evidence log](docs/bug-log.md)

## Contribution and disclosure

BriefLens was developed by the Techno Titans project team. Record each member's actual code, testing, design and documentation contributions in the submission materials; planned assignments are not proof of completed work. Disclose Gemini, Groq when configured/used, Vercel, Render, frameworks, libraries and material AI assistance according to the hackathon rules.