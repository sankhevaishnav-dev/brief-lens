# BriefLens architecture — Round 2 core

## System overview

```mermaid
flowchart TD
  A[User pastes project request] --> B[React + Vite frontend]
  B -->|POST /api/briefs/analyze| C[FastAPI route]
  C --> D[Pydantic request validation]
  D --> E[Project type detection]
  E --> F[Load website, mobile-app or general-software checklist]
  F --> G[Gemini analysis with configured fallback chain]
  G --> H[Pydantic response validation]
  H --> I[Exact source-quote verification]
  I --> J[Deterministic gap, exclusion and vague-term checks]
  J --> K[Critical blocker and question generation]
  K --> L[Structured analysis]
  L --> B
  B --> M[Human review, edit and copy]
```

## Components

### Frontend

The React application accepts one original client request and calls the FastAPI analysis endpoint. The report presents the original wording, requirement status, quote-verification status, missing fields, blockers, deliverables and prioritised client questions. The brief is editable in the browser; copy actions format the current edited values. The user must confirm review before copying.

The frontend uses `VITE_API_URL` as a public API-base configuration value. The Round 2 core branch does not provide a saved-project library, server-side project persistence, cross-device backup, client-reply workflow, version history or file exports. Theme preference is stored in browser local storage; the project request/report is not saved by the app.

### API and validation

FastAPI exposes `POST /api/briefs/analyze`, plus root and health endpoints. Pydantic validates request length and the structured analysis response. The analysis route rejects text that does not match the configured project-related vocabulary before calling the AI service.

### Project type and checklists

`detect_project_type` classifies request text into three baseline categories:
- `website`
- `mobile_app`
- `general_software`

The analysis service loads the matching JSON file from `backend/app/checklists` and validates its type, unique field names, labels and critical flags before calling the AI provider. If a requested checklist file is unavailable, the loader falls back to the general software checklist. Classification is phrase-based, not semantic.

### AI provider chain

The backend uses Google Gemini as the primary provider through the `google-genai` SDK and configured `GEMINI_MODEL`. After repeated primary-model HTTP 503 responses, it tries `GEMINI_FALLBACK_MODEL`. If that model also returns an API error and `GROQ_API_KEY` is configured, the service calls Groq's OpenAI-compatible chat-completions endpoint using `GROQ_MODEL` with JSON-object mode. The Groq key is optional and read server-side.

Provider output is parsed and validated by the Pydantic response model, then passes through quote verification and deterministic post-processing. Groq is a separate provider, not a guaranteed free service. Production Groq configuration must not be claimed unless independently verified.

### Deterministic validation and rules

- Quote verification checks whether the returned source quote is an exact substring of the original request. Unsupported Confirmed items are downgraded.
- Checklist gap detection marks missing or unresolved project detail values as TBC.
- Exclusion detection attempts to remove fields/questions explicitly ruled out by the client.
- Vague-term detection flags configured terms such as modern, simple, ASAP and user-friendly.
- Critical blocker detection identifies missing checklist fields marked critical.
- Question generation creates prioritised questions linked to missing fields/blockers.
- Deadline handling keeps relative, yearless or explicitly conflicting dates unresolved where supported by the deterministic rules.

Advanced semantic contradiction detection and automatic client-reply reconciliation are not part of this Round 2 core build. Human review is required when wording is ambiguous or conflicting.

## Deployment

- Frontend: Vercel
- Backend: Render
- AI providers: Google Gemini (primary and secondary models), with optional Groq fallback when configured.

The production frontend is configured through `VITE_API_URL`. The backend uses `FRONTEND_ORIGINS` to configure CORS. Keep Gemini and Groq credentials on the backend only. The branch `round2-core-only` is not automatically deployed; the live production URLs may still serve the previously deployed feature-rich build.

## Data handling, privacy and security

- The original request is sent to Gemini for analysis and may be sent to Groq if the configured fallback is invoked.
- This branch does not store project requests in a BriefLens server-side database and does not provide account, save, restore or delete-project APIs.
- Theme preference alone is stored in browser local storage.
- Keep API keys server-side. Do not place credentials in frontend variables or commit them.
- Do not paste unnecessary personal, confidential or sensitive information.
- The application does not establish provider retention or deletion behaviour. Consult the applicable provider terms and settings.
- Review generated output before copying or sharing it. A user edit is not source evidence or client agreement.

This description is not a security certification or legal privacy notice.

## Human review

The generated report is a decision-support draft, not a contract or guaranteed interpretation. Review every requirement and source quote, resolve TBC fields with the client, inspect blockers and edit the brief before sharing it. A matching quote proves phrase presence only; it does not prove semantic correctness.

## Known architecture limitations

- Exact substring verification proves phrase presence only, not semantic entailment.
- Project-type detection is phrase-based and may misclassify ambiguous requests.
- Vague-term and exclusion rules are pattern-based and do not cover every phrasing or context.
- Advanced semantic contradiction detection is not included; ambiguous or conflicting instructions require human review.
- Gemini output is validated by Pydantic and deterministic post-processing; validation does not guarantee correctness.
- Provider fallback depends on configuration, model availability, service limits and credentials.
