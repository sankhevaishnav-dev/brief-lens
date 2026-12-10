# BriefLens — Round 1 complete feature inventory and Round 3 status

**Working branch:** `round3-all-features`  
**Source of truth:** `BriefLens Document A4.pdf` (Round 1), supported by the problem statement and Round 2 task plan.  
**Rule:** A feature is only marked *verified* after its tests and relevant user workflow have run. CI success is not the same as live production verification.

The extended round requires us to implement Round 1's core, optional and future-scope items. This tracker supersedes the earlier baseline/status tables.

## 1. Core request-to-brief workflow

| Requirement | Current implementation | Status |
|---|---|---|
| Paste and preserve the original client request | Original request is retained in the report and saved project payload | Implemented; baseline workflow previously exercised |
| Extract confirmed and unclear requirements | AI structured extraction with Pydantic response validation | Implemented |
| Verify exact source phrases | Quote verification checks source substrings and downgrades unsupported confirmed items | Implemented |
| Identify missing requirements and mark TBC | Deterministic checklist gap detection and merge with AI gaps | Implemented |
| Detect vague terms and subjective preferences | Deterministic vague-term rules; subjective design descriptions are sanitised | Implemented |
| Handle relative deadlines | Relative wording is not treated as a confirmed calendar date | Implemented |
| Handle conflicting deadlines | Conflicting dates are marked unclear and the extracted deadline is cleared | Implemented |
| Handle yearless dates | Day/month dates without a year are marked unclear; deadline stays TBC | Implemented; new regression tests added |
| Detect exclusions and negation | Explicit exclusions are preserved and excluded from missing-field suggestions where applicable | Implemented |
| Detect contradictions | Explicit payment-policy/deadline conflicts plus bounded same-request feature inclusion/exclusion contradictions (contact form, blog, search, login, notifications, booking, delivery, pickup, admin dashboard, multiple languages) | Partial: semantic patterns outside this vocabulary remain human-reviewed |
| Identify critical blockers | Checklist-driven blockers plus supported contradiction blockers | Implemented |
| Generate prioritised client questions | Gap-linked questions, including targeted templates for the supported project types | Implemented |
| Edit the project brief | Editable brief fields are present; provenance handling across every field still needs audit | Partial |
| Preserve user-edit provenance | User-edited fields are labelled separately from source evidence in the report/export | Partial; verify all edit paths |
| Deliverables checklist | Interactive checklist with completion state | Implemented |
| Copy brief, checklist and questions | Separate copy actions; resolved follow-up gaps are filtered from open-question/checklist copies | Implemented |
| Readiness score | Completeness score and blockers are shown separately; score is recalculated after mapped client answers | Implemented; additional edge-case tests/manual checks pending |

## 2. Client response and paste-back workflow

| Requirement | Current implementation | Status |
|---|---|---|
| Client response form | In-product form lets the project owner paste a client reply and map answers to open decisions | Implemented |
| Manual paste-back of client reply | Raw reply is stored separately from the original request | Implemented |
| Match answers to gaps/questions | User maps each answer to a specific missing field | Implemented |
| Resolve / unclear / not applicable states | Each mapped answer has one of these states | Implemented |
| Update TBC values | Client answer and provenance are retained separately; original source quote is not overwritten | Implemented |
| Recalculate readiness | Uses the original baseline score and current resolution states | Implemented; verify edge cases |
| Reconcile new conflicts | `POST /api/briefs/reconcile` detects opposing payment instructions, explicit deadline changes and bounded feature-scope reversals across original/follow-up messages | Partial: deterministic patterns only |
| Full AI re-analysis of replies | Follow-up replies are not yet semantically re-analysed by an LLM | Not implemented; do not claim |

## 3. PostgreSQL/PostgreSQL persistence, APIs and version history

| Requirement | Current implementation | Status |
|---|---|---|
| Storage adapter | Neon/PostgreSQL when `DATABASE_URL` is configured; SQLite fallback for local development and tests | Implemented on the working branch; Neon integration test pending |
| Save project | `POST /api/briefs` | Implemented |
| Retrieve project | `GET /api/briefs/{id}`, requires `X-Project-Token` | Implemented |
| Edit project | `PATCH /api/briefs/{id}`, atomically authorizes, updates the payload and allocates a unique snapshot version | Implemented; concurrent-update regression test and PostgreSQL-backed CI passed |
| List version history | `GET /api/briefs/{id}/versions` | Implemented |
| Restore version | `POST /api/briefs/{id}/restore`; restore creates a new version and retains history | Implemented |
| Delete project and history | `DELETE /api/briefs/{id}`, cascading deletion | Implemented |
| Payload validation | JSON-serialisable payload with 500 KB limit | Implemented |
| Access control | Random bearer token returned once; only token hash is stored; invalid token and unknown ID share not-found response | Implemented |
| Frontend save/open/update/delete | Explicit UI actions call the server APIs; local browser record retains project ID/token | Implemented; browser workflow pending |
| Cross-device transfer | User-controlled JSON access backup export/import transfers project ID and bearer token | Implemented; two-device test pending |
| User accounts / token recovery | No account login, token rotation or recovery mechanism | Not implemented; documented limitation |
| Durable hosted storage | PostgreSQL adapter uses `DATABASE_URL`; intended free provider is Neon, while Render remains on its free plan | Code adapter added; PostgreSQL CI passed. Free Neon project/connection string and hosted smoke test remain manual/pending. Do not claim hosted durability until verified. |

## 4. Exports and integrations

| Requirement | Current implementation | Status |
|---|---|---|
| Copy brief, questions and checklist | Copy controls | Implemented |
| ReportLab PDF export | PDF builder and token-protected `GET /api/briefs/{id}/export` endpoint | Implemented; API PDF generation test passed; browser download verification pending |
| Print-friendly report | A4 print stylesheet | Implemented; browser print verification pending |
| Task export | CSV export with task, description, status and source request | Implemented; browser verification pending |
| Optional integration | User-triggered `.ics` calendar-file export | Implemented as file-based calendar interoperability |
| Calendar safety | Export requires a Confirmed requirement with a verified source quote containing a year-qualified date | Implemented |
| Direct third-party calendar connection | No Google/Outlook account API or background sync | Not implemented; no provider was prescribed in Round 1 |
| Public shareable project URL | Not provided; private access backup is used instead to avoid an unauthenticated public link | Intentionally omitted |

## 5. Project-type templates

Existing website, mobile-app and general-software templates are retained. The branch adds dedicated templates for:

- E-commerce / online ordering
- Restaurant booking / reservations
- Fitness and class booking
- Inventory / stock management
- Analytics dashboards
- APIs
- Client/customer portals
- Desktop applications

The template loader validates category, unique field names, labels and critical flags. Deterministic applicability rules prevent selected inventory and fitness gaps from appearing in unrelated projects. Domain-specific question templates are included.

**Status:** Implemented. CI tests pass; representative live AI analyses and evaluation coverage for every new category are still required.

## 6. Reliability, privacy, accessibility and documentation

| Area | Current state | Remaining verification |
|---|---|---|
| AI schema validation and quote checks | Existing structured-output and quote-verification pipeline | Expand labelled evaluation |
| Provider retries/fallback | Existing Gemini fallback and optional Groq fallback | Verify production configuration and provider-outage path |
| Input and project payload limits | Analysis input limits and 500 KB stored-project payload validation | Verify edge cases |
| Secret handling | Provider keys remain server-side; project bearer token is stored in browser localStorage for the saved-project UX | Review XSS/browser-profile risk; keep backup private |
| Stored-data deletion | Token-protected project deletion removes version history | Verify against deployed database |
| Database durability | PostgreSQL adapter via `DATABASE_URL`; SQLite fallback for local development | Configure free Neon and verify hosted persistence before production use |
| HTTPS/CORS | Existing deployment configuration | Recheck against new endpoints |
| Accessibility | Existing labels/focus styles; new controls have labels/ARIA text | Full keyboard, contrast and screen-reader audit pending |
| Responsive layout | Existing responsive layout | Test phone, tablet and desktop |
| Observability | Safe exception-type logging in new storage/export paths | Review all logs for secrets and unnecessary client content |
| README/architecture/testing docs | Updated for new features and known limitations | Final review after production verification |
| Team/demo/limitations statement | Existing submission documentation | Update final evidence after Round 2-priority improvements |

## 7. Automated verification completed

GitHub Actions run [#101](https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/48469185056), commit `dc2cf587526fc485c48f1e33981d1ed7b87f98e168010ccfea396afed1a00968`:

- Backend: **passed**, including the PostgreSQL 16 service-backed test suite.
- Frontend dependency installation: **passed**.
- Frontend ESLint: **passed**.
- Frontend production build: **passed**.

This verifies automated tests on GitHub-hosted runners. It does not verify the live Render service, free Neon configuration, or browser workflows on the deployed application.

## 8. Remaining work before declaring the feature phase complete

1. Run the current branch on the team's Windows environment and confirm lint/build/tests.
2. Create a free Neon database, set Render's `DATABASE_URL`, and verify create/retrieve/update/restore/delete across a backend restart/redeploy.
3. Run browser end-to-end tests for client reply mapping, readiness, version history, private backup/import, PDF, CSV, calendar and print.
4. Run representative AI evaluations for all 11 project categories, yearless deadlines, contradictions, negation, malformed outputs and provider failures.
5. Reconcile measured quote accuracy, gap coverage and latency against labelled expected outputs; do not present targets as results.
6. Once those feature checks are complete, move to the Round 2 win-focused improvement phase: prioritise extraction accuracy, contradiction/gap coverage, usability/accessibility and demo reliability.
7. Keep Vercel deployment work last, as agreed.

## 9. Scope boundaries

BriefLens is a request-to-brief clarification tool. This plan does not silently expand it into a full project-management system, public client portal, price estimator, payment processor or email/chat platform. A public share URL and direct third-party calendar API connection are not included; the private bearer-token transfer and user-imported calendar file are the safer, limited alternatives.
