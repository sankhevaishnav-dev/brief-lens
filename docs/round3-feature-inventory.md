# BriefLens Round 3 — Complete Feature Inventory

Baseline branch: `main`  
Baseline commit: `2b085eea970f1f4cd0103482d239cd427dd234b9fc48443ea5465a234bf5db11`  
Working branch: `round3-all-features`

This inventory combines the Round 1 PDF, Round 2 task plan, improvement roadmap and baseline source inspection. The extended-round instruction is to implement **all features listed in the Round 1 plan, including later/stretch and optional items**, not only the Day-1/core subset. "Present" means implementation was found in source; it does not mean every behaviour has passed end-to-end verification.

## A. Core request-to-brief workflow

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Paste original client request and preserve original wording | Present | Retest limits, whitespace and long inputs |
| Detect project category | Partial: website, mobile app, general software | Expand categories and improve classification precedence |
| Extract requirements and classify Confirmed / Unclear | Present | Improve semantic edge cases and conditional statements |
| Attach exact source quote to requirements | Present | Measure quote correctness, not only substring presence |
| Verify source quotes and downgrade unsupported claims | Present | Expand punctuation, paraphrase and fabricated-quote tests |
| Detect vague/subjective wording | Present | Broaden vocabulary and context-aware handling |
| Detect relative and incomplete deadlines | Added yearless day/month detection; relative, yearless and conflicting dates clear extracted deadline and retain Unclear evidence | Pending regression/evaluation verification |
| Detect missing checklist fields | Present for three templates | Expand templates and audit applicability |
| Detect critical blockers | Present | Validate blockers against final unresolved decisions |
| Detect contradictions | Partial: explicit payment conflict and conflicting deadlines | Generalise across scope, features, dates, platforms and exclusions |
| Preserve explicit exclusions / negation | Present | Expand phrasing and clause-scope regression tests |
| Generate prioritised client questions linked to gaps | Present | Improve relevance, deduplication and conditional questions |
| Generate deliverables checklist | Present | Ensure it never turns unclear wording into settled scope |
| Generate editable brief | Present | Ensure every unresolved field consistently displays TBC |
| Track edits as user-edited / not source-verified | Partial | Make provenance consistent across all edited fields |
| Synchronise edited overview and dependent content | Partial | Replace narrow special-case sync with predictable editing behaviour |
| Require human review before copy actions | Present | Retest all copy formats and edited content |
| Readiness score | Present | Verify applicability, answer resolution and score recomputation |

## B. Client response and decision-resolution workflow

The Round 1 workflow describes a builder manually pasting the client's reply back (page 5); the feature list also names a client response form (page 8). Implement both an in-product response form and a manual paste-back path.

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Copy prioritised questions for client | Present | Retest |
| Client response form | Added in-product form for pasting client reply and mapping answers to each open field | Pending browser verification |
| Paste client response back into BriefLens | Added paste-back field and manual mapping to open decisions | Pending browser verification |
| Match answers to open questions / gaps | User maps each answer to a specific missing field; mapping is reviewable | Pending edge-case verification |
| Update TBC fields from client answers | Follow-up answers stored with provenance separately from original request quotes | Pending verification |
| Reanalyse follow-up answers and detect new conflicts | Added deterministic reconciliation endpoint for payment-policy and explicit deadline conflicts; no LLM re-analysis of replies yet | Pending API/UI tests; semantic conflict coverage remains limited |
| Mark decisions resolved / still unclear / not applicable | Added resolution states to client response workflow | Pending verification |
| Recalculate readiness after answers | Recalculated from baseline score, resolved answers and N/A decisions | Pending calculation tests |

## C. Project storage and history

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Save project in current browser | Present using localStorage | Preserve compatibility and improve error handling |
| Reopen saved project in same browser | Present using localStorage | Retest |
| Optional SQLite persistence (Round 1 page 8) | Missing | Implement SQLite-backed storage |
| Persistent server-side project retrieval | Missing | Implement |
| Cross-device project access | Added user-controlled JSON backup/import of project ID and bearer token; no account system or public share link | Pending two-device verification and durable Render disk configuration |
| Save edits and client answers | Partial/local only | Persist all workflow state |
| Version history / snapshots | Missing | Implement snapshots on meaningful changes |
| Restore previous version | Missing | Implement with explicit confirmation |
| Delete project and associated history | Partial/local only | Implement safely for persistent records |

## D. Export, task export and sharing

Round 1 page 8 names copy/export; page 11 explicitly lists task export as future scope. The PDF does not prescribe a task-export provider or file format, so select and document a practical format during implementation rather than claiming one was specified.

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Copy brief | Present | Retest formatting and provenance |
| Copy requirements/checklist | Present | Include source evidence and unresolved state consistently |
| Copy client questions | Present | Retest |
| Optional ReportLab PDF export (Round 1 page 8) | Added ReportLab PDF builder and token-protected export endpoint | Pending dependency install and API test |
| Print-friendly report | Added A4 print stylesheet for report view | Pending browser/print verification |
| Task export | Added CSV export of task, description, status and source request | Pending browser verification |
| Shareable project link | Missing | Evaluate and implement if privacy/security can be handled safely |

## E. Templates and domain coverage

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Website checklist | Present | Expand and validate conditional fields |
| Mobile application checklist | Present | Expand platforms, roles, auth, integrations and feature-specific decisions |
| General software checklist | Present | Expand and improve domain selection |
| Additional project-type templates (Round 1 pages 8 and 11) | Added dedicated templates for e-commerce, restaurant booking, fitness booking, inventory, dashboard, API, portal and desktop app; template contract validation added | Pending full analysis/evaluation tests |
| E-commerce / online ordering | Dedicated e-commerce checklist and targeted questions | Pending analysis verification |
| Restaurant booking | Dedicated reservation checklist and targeted questions | Pending analysis verification |
| Fitness/class booking | Dedicated class booking checklist, applicability rules and targeted questions | Pending analysis verification |
| Inventory/stock software | Partial conditional fields | Improve applicability and questions |
| Dashboard / API / portal / desktop software templates | Dedicated templates and category detection added | Pending analysis verification |
| Reusable template schema and validation | Added checklist type/field/label/duplicate/critical-flag validation and template loading tests | Pending test execution |

## F. Optional integrations

Round 1 page 11 lists optional integrations as future scope but does not name specific services. Treat this as an implementation requirement for an integration capability, not as evidence that any particular vendor was specified.

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Optional integrations capability | Added user-controlled .ics calendar-file export for explicit year-qualified deadlines; no third-party credentials or background sharing | Pending calendar import verification; direct calendar API connection not implemented |
| Integration settings / credentials handling | Not found | Keep secrets server-side; provide explicit user configuration and safe failure behaviour |
| Integration disclosure and privacy controls | Partial | Explain what data is sent, to whom and when; require user action before sharing |

## G. API and architecture items from Round 1

| Feature | Baseline status | Round 3 work |
|---|---|---|
| POST /api/briefs/analyze | Present | Preserve and regression-test |
| Optional GET /api/briefs/{id} retrieval | Missing | Implement with persistence and access control |
| Optional PATCH /api/briefs/{id} edits/review decisions | Missing | Implement with validation and version snapshots |
| Optional GET /api/briefs/{id}/export | Added token-protected PDF export endpoint | Pending API test |
| Brief / Requirement / Question / Version data model | Partial | Implement consistent relational records and references |
| API documentation and error contracts | Present partially | Update and test all new endpoints |

## H. Reliability, security and responsible use

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Request validation and size limits | Present | Retest boundary cases |
| Structured model output and Pydantic validation | Present | Expand malformed-output tests |
| Gemini transient retry and alternate model | Present | Retest |
| Optional independent Groq fallback | Present in code; production configuration not verified | Verify safely without exposing secrets |
| User-safe API errors | Present | Test timeout, quota and provider outage |
| Prompt-injection boundary | Present | Expand adversarial regression tests |
| CORS configuration | Present | Verify production origins |
| Privacy disclosure | Present in UI and README | Keep aligned with actual data flow |
| HTTPS, server-side API keys, restricted access to stored briefs | Partial / deployment-dependent | Verify for all new storage and integration routes |
| Retention period and deletion process | Not fully established | Define and implement before production use of persistent data |
| Accessibility / keyboard support | Partial | Audit keyboard, focus, labels, contrast and semantics |
| Responsive layouts | Partial | Test mobile, tablet and desktop |
| Observability / diagnostics | Partial | Add safe request-level diagnostics without logging secrets or unnecessary client content |

## I. Testing, documentation and delivery

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Backend automated tests | Present; latest recorded developer result is 121 passed, 1 warning | Re-run on Round 3 branch |
| Frontend lint and build | Present; latest recorded developer result passed | Re-run on Round 3 branch |
| Ten labelled Round 2 scenarios | Present and latest raw run completed 9 model cases + 1 expected rejection | Retain as baseline; add regression cases |
| Field-level quote verification metric | Not yet calculated for the latest full run | Annotate numerator / denominator |
| Gap coverage metric | Not yet calculated | Annotate applicable expected gaps |
| Processing-time metric | Raw durations available | Report median and per-case times |
| Editable-output metric | Not formally measured | Verify all valid runs and user interactions |
| Edge-case evaluation | Partial historical cases | Add yearless dates, contradictions, negation, repeated requirements, invalid quotes and provider failures |
| Architecture documentation | Present | Update for database, response workflow, exports, integrations and templates |
| Testing documentation | Present | Record Round 3 commands, environment and evidence |
| README and setup instructions | Present | Keep feature claims and deployment/provider details accurate |
| Privacy/security/accessibility/limitations statement | Partial | Update after implementation and verification |
| Team contributions and demo materials | Present | Update to reflect actual completed work |
| Render deployment | Existing live backend | Deploy only after tested changes are ready |
| Vercel deployment | Existing frontend; prior quota/deployment issues documented | Last priority, after complete product verification |

## J. Implementation sequence

1. Fix correctness and consistency defects in the existing workflow: TBC normalisation, yearless/relative dates, readiness score invariants, conflict and exclusion handling.
2. Implement the client response form and manual paste-back decision-resolution workflow.
3. Implement SQLite persistence, retrieval/update APIs, edit/answer persistence, version history and restore.
4. Implement ReportLab PDF export, print layout and task export.
5. Expand project categories, templates and domain-specific rules.
6. Define and implement the optional integrations capability with explicit privacy, permission and setup controls.
7. Improve extraction quality, contradiction detection, security, accessibility and responsive UX.
8. Run backend/frontend suites, expanded labelled evaluation, browser workflow checks and production smoke tests.
9. Update documentation and submission evidence; deploy only after verification. Vercel is last priority.

## Integrity and safety rules

- The extended-round scope includes every Round 1 planned, later/stretch and optional feature listed above; do not drop items because they were labelled optional.
- Do not mark a feature complete merely because code exists; require tests or a documented manual verification.
- Preserve the original client request and source evidence.
- User-provided follow-up answers may resolve a decision, but must be labelled as client-supplied follow-up evidence, not as a quote from the original request.
- Never silently convert an Unclear item or an assumption into a Confirmed requirement.
- Keep explicit exclusions and unresolved contradictions visible.
- Readiness is information completeness, not project success; keep critical blockers visible.
- Do not claim cross-device persistence, production fallback, PDF export, integrations, accessibility compliance or accuracy metrics until verified.
- Keep all work on `round3-all-features`; do not commit directly to `main`.


## Implementation progress — 8 December 2026

This section records actual Round 3 branch changes separately from the baseline inventory above. A code change is not marked verified until the automated tests and relevant user workflow have been run.

| Feature | Branch implementation status | Verification status |
|---|---|---|
| SQLite project persistence | Implemented in `backend/app/services/project_store.py` using the Python standard library | Focused tests added; pending local execution |
| Project save API | Implemented: `POST /api/briefs` | Pending API test |
| Token-protected retrieval | Implemented: `GET /api/briefs/{id}` with `X-Project-Token` | Pending API test |
| Project edits and version snapshots | Implemented: `PATCH /api/briefs/{id}` creates a new snapshot | Pending API test |
| Version history | Implemented: `GET /api/briefs/{id}/versions` | Pending API test |
| Restore previous version | Implemented: `POST /api/briefs/{id}/restore` restores as a new version | Pending API test |
| Project deletion | Implemented: `DELETE /api/briefs/{id}` cascades to history | Pending API test |
| Storage unit tests | Added `backend/tests/test_project_store.py` for token enforcement, CRUD, snapshots, restore and cascade deletion | Not yet executed in this environment |
| Frontend-to-server persistence | Explicit save/open/update/delete actions call the token-protected API; browser localStorage retains the project ID and bearer token | Pending local lint/build and end-to-end run |
| Persistent production disk | Requires deployment configuration and verification of `BRIEFLENS_DB_PATH` on Render | Not configured/verified |

**Important limitation:** The project token is a bearer credential, not user-account authentication. The token hash is stored server-side; the raw token is returned only on creation. Anyone who obtains the token can access that project. The frontend must retain it securely and avoid exposing it in shareable URLs or logs. Server-side durability also depends on configuring a persistent Render disk; SQLite on an ephemeral filesystem is not durable across redeployments.

**Next implementation sequence:** connect the UI to save/retrieve/update/delete APIs; implement the client response form and paste-back workflow with provenance; add export endpoints (PDF and task format); add domain-specific templates; then implement and verify a documented optional integration. After all Round 1 items are implemented, prioritise the Round 2 score-driving reliability, technical-depth and usability improvements.

| Frontend project API integration | Save, retrieve on open, update on save, and server deletion are wired in `frontend/src/App.jsx` | Pending frontend lint/build and live API workflow |

| Project version history UI | Added history panel and explicit restore confirmation; restores are new snapshots | Pending browser/API verification |
| PDF dependency | Added `reportlab==4.2.5` to backend requirements | Pending install/build verification |
| Project payload validation | Added JSON-serializable payload check and 500 KB limit | Pending schema tests |

| Domain-specific question generation | Added targeted question templates for e-commerce, restaurant booking, fitness, inventory, dashboard, API, portal and desktop categories | Pending test execution |
| Follow-up conflict reconciliation | Added `POST /api/briefs/reconcile` and regression tests for payment/deadline contradictions | Pending test execution; does not detect every semantic contradiction |

| Private project backup/import | Added export/import of the project ID and bearer token for user-controlled cross-device transfer | Pending two-device verification; backup must be kept secret |

| Yearless explicit deadline regression | Added deterministic downgrade for day/month dates without a year and tests for year-qualified versus yearless dates | Pending CI execution |


## Automated verification milestone

<badge>CI passed</badge> At commit `b2b6007c87819b32f85066facc8993f50719c1e3e938e541c919e309ce2ec9f6`, GitHub Actions run [#34](https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/48032218629) reported 165 backend tests passed (1 dependency deprecation warning), frontend lint passed and frontend production build passed. This verifies the code at that commit. Documentation commits after it do not change application code.

Still pending: local Windows verification, live Render SQLite persistence/disk configuration, browser end-to-end tests for save/restore/backup/client reply/PDF/CSV/calendar flows, and a structured evaluation run on the new domain templates.
