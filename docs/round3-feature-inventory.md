# BriefLens Round 3 — Complete Feature Inventory

Baseline branch: `main`  
Baseline commit: `2b085eea970f1f4cd0103482d239cd427dd234b9fc48443ea5465a234bf5db11`  
Working branch: `round3-all-features`

This inventory combines the Round 2 task plan, the improvement roadmap, and a source inspection of the baseline repository. "Present" means implementation was found in source; it does not mean every behaviour has passed end-to-end verification.

## A. Core request-to-brief workflow

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Paste original client request and preserve original wording | Present | Retest limits, whitespace and long inputs |
| Detect project category | Partial: website, mobile app, general software | Expand categories and improve classification precedence |
| Extract requirements and classify Confirmed / Unclear | Present | Improve semantic edge cases and conditional statements |
| Attach exact source quote to requirements | Present | Measure quote correctness, not only substring presence |
| Verify source quotes and downgrade unsupported claims | Present | Expand punctuation, paraphrase and fabricated-quote tests |
| Detect vague/subjective wording | Present | Broaden vocabulary and context-aware handling |
| Detect relative and incomplete deadlines | Partial | Handle missing year, relative dates and conflicting dates |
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

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Copy prioritised questions for client | Present | Retest |
| Paste client response back into BriefLens | Missing as a complete workflow | Implement |
| Match answers to open questions / gaps | Missing | Implement with reviewable mapping |
| Update TBC fields from client answers | Missing | Implement without treating unverified text as original-source evidence |
| Reanalyse follow-up answers and detect new conflicts | Missing | Implement |
| Mark decisions resolved / still unclear / not applicable | Missing | Implement |
| Recalculate readiness after answers | Partial foundation only | Connect to resolution state and test |

## C. Project storage and history

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Save project in current browser | Present using localStorage | Preserve compatibility and improve error handling |
| Reopen saved project in same browser | Present using localStorage | Retest |
| Persistent server-side storage | Missing | Implement database-backed persistence |
| Cross-device project access | Missing | Implement through server-side storage and project identifiers |
| Save edits and client answers | Partial/local only | Persist all workflow state |
| Version history / snapshots | Missing | Implement snapshots on meaningful changes |
| Restore previous version | Missing | Implement with explicit confirmation |
| Delete project and associated history | Partial/local only | Implement safely for persistent records |

## D. Export and sharing

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Copy brief | Present | Retest formatting and provenance |
| Copy requirements/checklist | Present | Include source evidence and unresolved state consistently |
| Copy client questions | Present | Retest |
| PDF export | Missing | Implement polished, printable PDF with evidence, decisions, deliverables and questions |
| Print-friendly report | Partial browser capability only | Add intentional print stylesheet/layout |
| Shareable project link | Missing | Evaluate and implement if privacy/security can be handled safely |

## E. Templates and domain coverage

| Feature | Baseline status | Round 3 work |
|---|---|---|
| Website checklist | Present | Expand and validate conditional fields |
| Mobile application checklist | Present | Expand platforms, roles, auth, integrations and feature-specific decisions |
| General software checklist | Present | Expand and improve domain selection |
| E-commerce / online ordering | Partial within website rules | Dedicated requirements and payment/fulfilment separation |
| Restaurant booking | Partial within website rules | Booking-specific constraints and no inferred payments/delivery |
| Fitness/class booking | Partial conditional fields | Improve applicability and end-to-end tests |
| Inventory/stock software | Partial conditional fields | Improve applicability and questions |
| Dashboard / API / portal / desktop software templates | Not established as dedicated templates | Add appropriate categories/checklists |
| Reusable template schema and validation | Partial JSON checklist structure | Formalise and test template loading |

## F. Reliability, security and responsible use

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
| Accessibility / keyboard support | Partial | Audit keyboard, focus, labels, contrast and semantics |
| Responsive layouts | Partial | Test mobile, tablet and desktop |
| Observability / diagnostics | Partial | Add safe request-level diagnostics without logging secrets or client content unnecessarily |

## G. Testing, documentation and delivery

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
| Architecture documentation | Present | Update for database, response workflow, exports and templates |
| Testing documentation | Present | Record Round 3 commands, environment and evidence |
| README and setup instructions | Present | Keep feature claims and deployment/provider details accurate |
| Privacy/security/accessibility/limitations statement | Partial | Update after implementation and verification |
| Team contributions and demo materials | Present | Update to reflect actual completed work |
| Render deployment | Existing live backend | Deploy only after tested changes are ready |
| Vercel deployment | Existing frontend; prior quota/deployment issues documented | Last priority, after complete product verification |

## H. Implementation sequence

1. Fix correctness and consistency defects in the existing workflow: TBC normalisation, yearless/relative dates, readiness score invariants, conflict and exclusion handling.
2. Implement the client response and decision-resolution workflow.
3. Implement persistent storage, edit/answer persistence, version history and restore.
4. Implement PDF export and print layout.
5. Expand project categories, templates and domain-specific rules.
6. Improve extraction quality, contradiction detection, security, accessibility and responsive UX.
7. Run backend/frontend suites, expanded labelled evaluation, browser workflow checks and production smoke tests.
8. Update documentation and submission evidence; deploy only after verification. Vercel is last priority.

## Integrity and safety rules

- Do not mark a feature complete merely because code exists; require tests or a documented manual verification.
- Preserve the original client request and source evidence.
- User-provided follow-up answers may resolve a decision, but must be labelled as client-supplied follow-up evidence, not as a quote from the original request.
- Never silently convert an Unclear item or an assumption into a Confirmed requirement.
- Keep explicit exclusions and unresolved contradictions visible.
- Readiness is information completeness, not project success; keep critical blockers visible.
- Do not claim cross-device persistence, production fallback, PDF export, accessibility compliance or accuracy metrics until verified.
- Keep all Round 3 work on `round3-all-features`; do not commit directly to `main`.
