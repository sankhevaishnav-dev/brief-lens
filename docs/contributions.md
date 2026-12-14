# Team contributions and disclosures — Round 3

## Role allocation from the original plan

The table below reproduces the role allocation from the team's Round 1 PDF, page 11. It is historical planned ownership only. It must **not** be presented as proof that the person completed every listed task in Round 3.

| Team member | Planned role | Original planned responsibilities |
|---|---|---|
| Vaishnav Sankhe | Team Leader | Coordination and final pitch; backend/API and AI extraction; prompt and schema design. |
| Disha Poojary | Frontend and UX | Request input screen; report view, editing and copy flow; usability feedback. |
| Shivraj Yadav | Rules and verification | Project checklists and rules; deterministic gap analysis; quote verification. |
| Manya Puthran | Testing and documentation | Sample test requests; gap-detection and quote-verification tests; documentation and demo script. |

**Source:** BriefLens Document A4.pdf, Round 1 — The Plan, page 11, section “Team plan and milestones”.

## Member-confirmed Round 3 statements

**Status: pending member confirmation for all four members.** Each person must review and write their own factual statement. Do not infer completed contributions from the role allocation, commit history, or this template.

| Member | Actual Round 3 work personally completed | Evidence links / commit or test references | Member approval |
|---|---|---|---|
| Vaishnav Sankhe | Pending | Pending | Pending |
| Disha Poojary | Pending | Pending | Pending |
| Shivraj Yadav | Pending | Pending | Pending |
| Manya Puthran | Pending | Pending | Pending |

## Technology, AI and hosting disclosures

- Frontend: React 19 and Vite.
- Backend: Python, FastAPI and Pydantic.
- Primary AI provider: Google Gemini.
- Same-provider fallback: a second configured Gemini model.
- Optional independent fallback: Groq, only when its key is configured and the fallback path is invoked. Do not claim it is enabled in production without verifying the production configuration.
- Hosting: Vercel for the frontend and Render for the backend.
- Database: PostgreSQL when `DATABASE_URL` is configured (Neon in the hosted candidate configuration); SQLite is used for local development when it is not configured.
- PDF generation: ReportLab.
- Dependencies, APIs, external services, templates, reused material and significant AI assistance must be disclosed in the final submission according to the organiser's rules. The application’s provider configuration and this repository are not, by themselves, a substitute for the team's complete AI-assistance/reused-material disclosure.

## Completion rule

This document is not complete until all four members approve their own statements and the evidence references are checked against the final release commit. If a member cannot confirm a statement, leave it out rather than estimating or attributing work to them.
