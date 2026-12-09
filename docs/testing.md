> **Latest local verification — 9 December 2026 (authoritative update):** The developer reported `python -m pytest -q` from the `backend` directory completed with **178 passed, 1 warning**. The warning was a third-party deprecation warning from the installed FastAPI telemetry package importing `opentelemetry._logs` (deprecated since OpenTelemetry 1.46.0). A focused mobile-app regression run completed with **4 passed**. These are developer-reported local results, not independent CI or production verification. The full-suite output did not establish production accuracy, accessibility, or completion of the ten-case labelled evaluation.

> **Latest local verification — 9 December 2026:** In the project conversation, the developer reported that `python -m pytest tests/ -v` completed with **149 passed, 1 warning** on Windows, Python 3.12.10 and pytest 9.2.0. The exact warning detail and duration were not included in the supplied output. The developer also reported successful frontend `npm.cmd run lint` and `npm.cmd run build` checks. These are developer-reported local results, not independent CI or production verification. The earlier 121-test run below is retained as a historical result.

> **Current status update — 8 December 2026 (supersedes older pending-status notes below):** The project developer reports that the complete backend suite now passes **120 tests with 1 warning**. The exact warning text, duration and environment details for this latest run were not supplied. The previously documented undecided-budget/authentication regression was fixed and the focused regression tests were reported passing; the deployed mobile-app scenario was then manually retested and both fields remained **Unclear/TBC**, with source wording preserved. Selected production edit/copy workflows were also manually checked. These are developer-reported results, not independent audits. Older sections below are retained as historical records and may describe the state before these later fixes; where they conflict, this dated update is the latest status. Do not infer that every listed edge case, metric or accessibility check has been completed.

> **Additional production regression check — 8 December 2026:** After the backend deliverable-description safeguard was deployed, the project developer submitted `Create a premium, simple website for a bakery` through the live application. Both “premium” and “simple” were returned as **Unclear**, each with the exact original source quote and a clarification reason. The generated deliverable description was `A website for a bakery` and did not repeat either subjective preference as a settled specification. The report also surfaced seven TBC fields and seven linked client questions. **Result: PASS for this specific T07-style production input.** This is a developer-reported manual production check, not an independent audit or proof that every subjective term/context is handled correctly.

# BriefLens testing record

## Deployment and API log spot-check — 9 December 2026

This is an infrastructure/log review, not a fresh browser-driven end-to-end test.

- Vercel reports the production deployment as **READY** and aliases it to `https://brief-lens-nine.vercel.app`. The deployed frontend commit is `bb052dcc88f5544500c163d9b47157c2eb24c818153ca9a23ab4a99e65cfa13c` on branch `ui/round2-workspace-refinement`.
- Render reports the backend service as **live**, with its latest successful deploy from `main` commit `2b085eea970f1f4cd0103482d239cd427dd234b9fc48443ea5465a234bf5db11` (prompt-boundary hardening).
- Render's environment-variable inventory contains the names `FRONTEND_ORIGINS`, `GEMINI_API_KEY`, `GEMINI_FALLBACK_MODEL`, `GEMINI_MODEL`, `GROQ_API_KEY` and `GROQ_MODEL`. The values are intentionally not exposed in this audit; therefore the exact allowed-origin value and whether each provider key is populated cannot be asserted from the inventory alone.
- Render request logs dated 8 December 2026 include successful `OPTIONS /api/briefs/analyze` and `POST /api/briefs/analyze` responses (HTTP 200). Logs also show a Gemini model temporarily unavailable followed by a successful analysis request. This is evidence of those specific historical requests, not a fresh 9 December smoke test or a guarantee of future provider availability.
- The same historical log window contains `GET /api/briefs?limit=50` returning HTTP 404. The current inspected frontend stores saved projects in browser `localStorage` and does not need a server-side project-list endpoint; treat this as an unsupported/stale request to investigate if it reappears, not proof that the current workspace flow is broken.
- A direct browser session, console/network inspection, private-window access test and fresh live analysis were not available during this review. Do not mark those acceptance checks complete on the basis of deployment status or server logs.

## Historical automated backend snapshot — 7 December 2026

A complete backend suite result of **109 passed, 1 warning** was reported after adding the payment-conflict clarification regression test on 7 December 2026. This is a historical snapshot and is superseded by the 8 December 2026 current-status update at the top of this document, which records **120 passed, 1 warning**. The exact duration, Python/pytest versions and warning text for the 109-test run were not supplied.

**Environment:** Local Windows backend environment. The exact Python version and warning text for this latest run were not supplied.  
**Command:**

```powershell
py -m pytest
```

This is a developer-reported local result, not independent CI or production verification. Passing unit tests do not prove production reliability or model accuracy.

Coverage represented in the backend suite includes:
- Website request classification.
- Android app request classification.
- iOS app request classification.
- General software fallback.
- Mobile-app precedence when a website is also mentioned.
- Case-insensitive matching.
- Explicit feature exclusions and contrastive clauses, including delivery, online ordering and table booking.
- Project-specific gap applicability and conditional booking/payment/delivery fields.
- Request-vocabulary validation for software systems and automation/workflow requests.
- Quote verification, vague-term detection, question-to-gap linking and blocker filtering.

Question-generation tests cover deadline clarification, deduplication, preserving existing questions, multiple blockers, empty labels, blockers absent from missing fields, and mobile-app-specific questions.

## Historical automated verification (7 December 2026)

Earlier local snapshots included 72 and 79 passing backend tests. These counts predate the latest regression tests and are retained only as historical context. Manual regression observations T15, T18 and T20 are recorded separately below.

## Latest local verification (7 December 2026)

The project developer subsequently reported the complete backend suite as **104 passed, 1 warning in 0.75s** on 7 December 2026, after pulling the live Groq fallback documentation. The environment was Windows, Python 3.14.8 and pytest 9.2.0. The warning was a FastAPI telemetry dependency deprecation warning for `opentelemetry._logs`. This is a developer-reported local Windows test run, not independent CI verification. Earlier 56-, 69-, 72-, 79-, 84- and 87-test results are historical snapshots and must not be presented as the latest result.

The warning count is not a test failure. Passing unit tests do not replace live Gemini integration or production end-to-end verification.

### Gemini transient-error retry regression tests

Added automated tests for the Gemini retry policy:

- HTTP 429 represented by the SDK's `ClientError` must retry.
- HTTP 503 represented by the SDK's `ServerError` must retry.
- Non-transient HTTP 400 must not retry.

These tests were run locally as part of the focused Gemini reliability suite; see the result below.

## Frontend static verification (7 December 2026)

The project developer reported that both frontend commands completed without errors after pulling the latest branch:

- `npm.cmd run lint` — completed without errors.
- `npm.cmd run build` — completed without errors.

This is a developer-reported local result. Exact command output, build duration and generated bundle details were not supplied. It verifies lint/build only; it does not replace browser-based functional, accessibility or production smoke testing.

## Manual evaluation protocol

The ten manually labelled Round 2 cases and their expected observations are maintained in [evaluation-set.md](evaluation-set.md). The team has now run and manually reviewed T01–T10; the observed outcomes are recorded below. Quote-verification and gap-coverage percentages remain unmeasured because field-level numerators and denominators have not been calculated. Keep supplementary edge-case results separate from the ten-case set.

## Required labelled evaluation set

The Round 2 task plan calls for at least ten manually labelled requests. The following are test scenarios, not measured results. Record actual outputs before marking any case as passed.

| ID | Input scenario | Expected checks |
|---|---|---|
| T01 | 5-page portfolio website with gallery, contact form, launch date and client-provided content | Extract each explicit detail with valid source quotes; do not invent unspecified fields |
| T02 | Modern website needed quickly | Flag vague wording; do not invent scope |
| T03 | Small-business website request with no other detail | Keep scope unresolved; surface missing fields and questions without inventing details |
| T04 | Bakery website, modern look, online orders, by next month | Preserve quoted facts; clarify style and relative date; identify relevant gaps |
| T05 | Website with no online payment functionality | Preserve exclusion; do not ask for an unnecessary payment provider |
| T06 | 5-page website, blog, contact form, by 15 December | Extract each explicit detail with exact quote |
| T07 | Simple, premium design | Mark subjective wording unclear and request concrete preferences |
| T08 | Restaurant website with table booking | Extract booking requirement and relevant missing booking details |
| T09 | Website for a business | Identify substantial gaps without fabrication |
| T10 | Greeting or unrelated text | Return helpful input validation rather than performing analysis |

## Manual regression results (7 December 2026)

The following outcomes were observed by the project developer while exercising the local BriefLens interface. These are qualitative manual checks, not a statistically representative accuracy evaluation. The test identifiers below extend the original T01–T10 scenario list.

| ID | Scenario | Observed result | Status / notes |
|---|---|---|---|
| T14 | Repeated e-commerce requirements (blog, cart, contact form each repeated) | Each requirement appeared once under Confirmed; no duplicate requirement rows were shown. | PASS |
| T15 | Conflicting launch dates (15 and 30 December 2026) | Both date statements were extracted, and an Unclear Project deadline entry explained the conflict. Deadline remained TBC and a critical blocker. | PASS with minor issue: the two conflicting date statements still appear individually as Confirmed; the interface should make their disputed status clearer. |
| T18 | Edit brief description and copy updated brief | Page count remained 3 after editing the description. Copy action produced the edited overview and retained the original scope/contact-form detail. | PARTIAL: copied scope still described a 3-page business website rather than consistently reflecting the photography portfolio wording. |
| T19 | Four-page photography portfolio with gallery, booking form, explicit no-payments exclusion and deadline | Page count, gallery, booking form, payment exclusion and 20 December 2026 deadline were extracted; only unresolved content, budget and completion criteria remained missing. | PASS |
| T20 | Six-page restaurant site with online menu and table booking; explicitly excludes online ordering and payment functionality | Menu and table booking were confirmed; online ordering and payment were retained as exclusions; deliverable described reservations without ordering/payments. | PASS with minor issue: delivery/pickup was still asked as a missing field although online ordering was explicitly excluded. |

These manual checks do not replace the full labelled evaluation set. In particular, T16 (injected fabricated-quote verifier test), API failure handling, fresh production end-to-end verification, accessibility checks and quantitative quote/gap metrics remain to be evidenced.

## Additional edge cases

- Empty, whitespace-only, minimum-length and maximum-length input.
- Very long input and request-size boundaries.
- Repeated or semantically duplicate requirements.
- Conflicting deadlines and contradictory requirements.
- Quote case, punctuation and whitespace variations.
- Missing/fabricated quote returned by the model.
- Gemini unavailable, timeout, quota/rate limit and malformed response.
- Explicit exclusions expressed in different wording/order.
- Mobile-app and general-software checklist selection.
- Editing the brief and confirming copied text reflects edits.
- Copy brief/checklist/questions in the deployed browser.
- Keyboard-only and narrow mobile layout usability.

## Metrics — not yet measured

Do not report targets as achieved results. For each manually labelled test, record the input, expected Confirmed/Unclear/Missing results, actual output, quote validity, missed gaps, invented claims, irrelevant/duplicate questions and pass/fail.

- **Quote verification:** Confirmed items with valid exact quotes ÷ all Confirmed items in the labelled set. Round 1 target: 100%.
- **Gap coverage:** Known missing fields detected ÷ all known missing fields in the labelled set. Round 1 target: at least 90%.
- **Processing time:** Submission to completed report. Round 1 target: under one minute under normal conditions.
- **Editable output:** Runs where brief, checklist and questions are editable/copyable ÷ all test runs. Round 1 target: 100%.
- **User feedback:** Record actual participant count and anonymised feedback; the plan's five-participant figure is an aim, not a result.

## Production verification status

The developer-reported production evidence includes homepage loading in Chrome Incognito, successful portfolio analysis, the 8 December mobile-app undecided-budget/authentication regression retest, the T07-style subjective-design regression retest, and selected production edit/copy workflows. These reports are limited manual checks, not an independent audit. Captured API request/response, CORS/network trace, console output and screenshots remain undocumented; do not claim those artifacts exist.

Vercel deployment inspection on 6 December 2026:
- The production alias `brief-lens-nine.vercel.app` currently points to a READY Vercel production deployment built from commit `36400062926cff6c5aa82363a9c75431dca7a59b5e9592f565bc93d7f567c068` (`ui: disclose optional Groq AI fallback`).
- The latest Git-connected production deployment for `main` at commit `ebc3a158e9094ed3fa8f103736670997a9a6a01470fb40eb503a3f766e454ced` is `ERROR` with `Cloning failed`; this is a source/integration failure, not evidence of a frontend build failure.
- A CLI production deployment attempt on 8 December was rejected because the Vercel team exceeded its daily deployment limit (`api-deployments-free-per-day`); the CLI advised retrying after 24 hours. Do not repeatedly retry or claim the latest commit is deployed.
- The latest Render backend deployment is `LIVE` at commit `8fbdc076fbcec0db01d04d09db384c30c2f809803955fbb513f231cd7dd042c0`. GitHub `main` is three commits ahead, but the difference consists only of `docs/bug-log.md`, `docs/testing.md` and `frontend/eslint.config.js`; no backend source file differs. The Render service remains configured for the `main` branch with `/health` as its health-check path.
- The team preference is CLI-only Vercel deployment. Revisit deployment only after the daily quota resets or the team owner resolves the quota; then verify the production alias and commit again.

## Test log template

| Date | Commit/build | Test ID | Expected result | Actual result | Quote valid? | Gap coverage | Invented/irrelevant output | Pass/fail | Defect/retest |
|---|---|---|---|---|---|---|---|---|---|
| YYYY-MM-DD | SHA / URL | T01 | ... | ... | ... | ... | ... | ... | ... |

## Known limitations

Literal quote matching validates exact phrase presence, not whether a requirement is correctly inferred. Phrase-based classification and deterministic language rules can miss paraphrases, negation scope and context. Conflicts require human review. A passing unit-test suite does not replace the labelled evaluation set or live deployment verification.


## Focused regression verification after documentation and reliability updates

On 7 December 2026, the project developer reported running `py -m pytest tests/test_evaluation_runner.py -v` from the backend directory after pulling the output-preservation change. Result: **2 passed, 1 warning in 0.78s**. This verifies the two new tests for retaining existing evaluation JSON files and selecting the next unused versioned output path. The warning text was not included in the report.

The explicit Gemini timeout regression suite was subsequently run locally after pulling the change. Result reported on 7 December 2026: **4 passed in 0.54s**. This covers retry behavior for transient 429/503 errors, no retry for a non-transient 400 error, and the explicit 45-second client timeout. The full backend suite was subsequently rerun: **84 passed, 1 warning in 0.88s** (developer-reported local result).

## Labelled evaluation results — 7 December 2026

All ten required cases T01–T10 were run individually through the local evaluation runner against `gemini-3.5-flash-lite`. The raw JSON outputs were manually reviewed against [evaluation-set.md](evaluation-set.md). **All ten cases were judged Pass** against their expected observations. T10 was correctly rejected by the project-term validation before model analysis.

| Case | Duration (seconds) | Manual result | Review note |
|---|---:|---|---|
| T01 | 12.714 | PASS | Explicit portfolio scope and client-provided content extracted with source quotes; unresolved fields surfaced. |
| T02 | 10.789 | PASS | “Modern” and “quickly” flagged Unclear; missing scope decisions and linked questions surfaced. |
| T03 | 5.645 | PASS | Broad small-business website request retained without inventing scope; gaps and questions generated. |
| T04 | Not recorded | PASS (retest) | Bakery, online orders, subjective design and relative deadline handled; payment and delivery/pickup gaps and questions present on retest. The first attempt was Partial and is not counted as the final outcome. |
| T05 | Not recorded | PASS | Explicit no-online-payment exclusion preserved; no payment-provider question generated. |
| T06 | Not recorded | PASS | Five pages, blog, contact form and “15 December” extracted with quotes; no year invented. |
| T07 | Not recorded | PASS, minor wording issue | “Simple” and “premium” flagged Unclear and design clarification requested. A deliverable description nevertheless said “simple and premium design as clarified”; the brief did not convert these terms into confirmed specifications. |
| T08 | Not recorded | PASS | Restaurant website and table booking extracted; booking-specific details requested without assuming payments, delivery or takeaway. |
| T09 | Not recorded | PASS | Only broad website request confirmed; substantial missing fields and linked questions surfaced. |
| T10 | 0.000 | PASS — expected rejection | Greeting rejected by the same project-term check used by the analysis endpoint; no model analysis or fabricated brief. |

**Run summary:** 10 cases; 9 completed Gemini analyses; 1 expected rejection; 0 runner errors. The model was `gemini-3.5-flash-lite`. Runs occurred on 7 December 2026. The runner metadata did not record branch/commit or browser, so those details are not claimed here. Only T01, T02, T03 and T10 durations are available in the recorded outputs; unrecorded durations are deliberately left blank rather than estimated.

These are manually reviewed outcomes for this ten-case sample, not an independently audited accuracy score. Quote verification and gap coverage percentages have **not** been calculated: the full set must be annotated item-by-item with the numerator and denominator defined in [evaluation-set.md](evaluation-set.md). The T04 result is the successful retest; the earlier T04 output missed payment and delivery/pickup gaps and was treated as Partial, not counted as the final case result.


## Browser-based frontend usability checks (7 December 2026)

The project developer manually exercised the local frontend in a browser and reported the following results:

| Check | Test method | Observed result | Status |
|---|---|---|---|
| Report generation | Analysed the bakery request and reviewed the generated report | Report displayed the brief, classifications, gaps, blockers, deliverable and linked questions | PASS |
| Edit persistence | Edited Project Overview, refreshed the page | Edited value remained after refresh | PASS |
| Saved project persistence | Used Save Project, refreshed the page | Saved project remained in the project list | PASS |
| Copy brief | Used the brief Copy action and pasted into a text editor | Generated brief and analysis content pasted successfully | PASS |
| Narrow viewport | Chrome device toolbar, 390 × 844 viewport | Developer reported layout remained readable and usable; no visible layout issue | PASS |
| Keyboard navigation | Used Tab, Enter and Space without mouse interaction | Developer reported controls were reachable, operable and visibly focused | PASS |
| Browser zoom | Increased browser zoom to 200% | Developer reported text and controls remained readable | PASS |

These are developer-reported manual checks on the local browser build, not automated accessibility audits. Browser, operating system and exact browser version were not recorded. The narrow-viewport and zoom checks were visual checks; no formal WCAG conformance claim is made. The copy check specifically verified the brief output pasted successfully; separate checklist and questions copy actions should be recorded only if individually tested.


## Production browser smoke check (7 December 2026)

The project developer opened the production URL, https://brief-lens-nine.vercel.app, in a Chrome Incognito window without signing in to Vercel. The homepage loaded successfully, and the developer reported that the application was working.

**Result:** PASS for unauthenticated production-site access and homepage loading.

This is a developer-reported manual smoke check. Browser version, screenshots, network trace, API request/response, console output and a specific production analysis input/output were not captured in the report. Therefore this result does not independently verify production CORS configuration, Gemini availability, or every end-to-end production action. The earlier local browser checks above must not be represented as production checks.


### Production AI analysis — portfolio request (7 December 2026)

The project developer submitted the following request through the production website and pasted the resulting report into the project review:

> Build a 4-page portfolio website with a gallery and contact form. Launch by 20 December 2026.

**Observed output:**
- Confirmed: four-page portfolio website, gallery and contact form, each with source wording.
- Confirmed: launch by 20 December 2026, with the full source phrase.
- Missing: project budget, content provider and definition of project completion.
- Critical blocker: definition of project completion.
- Generated deliverable: four-page portfolio website with gallery and contact form.
- Generated three client questions, each linked to its corresponding missing field.

**Result:** PASS for the reported production analysis output against the expected explicit requirements and unresolved decisions.

The report did not include browser network/console evidence or a timestamped API trace. This is a developer-reported production functional check, not an independently captured monitoring result.


## Additional raw evaluation outputs supplied for review — 7 December 2026

A further set of raw single-case runner outputs was supplied for T02, T04, T07, T08 and T10. The four model analyses used `gemini-3.5-flash-lite`; T10 was rejected before model analysis. These are a separate run sample and do not replace the earlier ten-case review.

| Case | Run timestamp (UTC) | Duration (seconds) | Review outcome | Findings |
|---|---|---:|---|---|
| T02 | 11:43:23 | 2.828 | PASS | “Modern website” and “quickly” are Unclear with source quotes; seven missing fields, four blockers and linked questions were returned. |
| T04 | 11:43:28 | 3.773 | PARTIAL | Bakery website and online orders are Confirmed; “modern look” and “by next month” are Unclear. The output lists six missing fields but omits payment method and delivery/pickup, both expected to be considered unresolved where applicable in T04. Do not infer online payment from online orders. |
| T07 | 11:43:32 | 2.816 | PARTIAL | “Simple” and “premium” are correctly Unclear with quotes, but `project_details.design_preferences` still contains “simple, premium” and the deliverable repeats “simple, premium design”. This risks carrying subjective, unresolved wording into generated scope instead of keeping it clearly unresolved. |
| T08 | 11:42:02 | 3.472 | PASS | Restaurant website and table booking are Confirmed with quotes; table-booking details and other relevant gaps are surfaced. No payment or delivery assumption is introduced. |
| T10 | 13:00:31 | 0.000 | PASS — expected rejection | Unrelated greeting rejected by the project-term check; no model analysis and no runner error. |

### Metrics available from this supplied subset

- **Quote verification (Confirmed items only): 5 / 5 = 100%** across the four supplied model-analysis outputs (T02, T04, T07 and T08). T02 contributes zero Confirmed items; the five Confirmed items across the other three outputs each have a source quote marked `quote_found`. This is a small, selected subset, not the full ten-case evaluation metric and not proof of semantic correctness.
- **Model-analysis duration:** four Gemini analyses; median **3.150 seconds** (2.816, 2.828, 3.472, 3.773 seconds). T10's 0.000-second pre-model rejection is excluded from this median.
- **Gap coverage:** not calculated. The supplied outputs do not include a complete manually annotated field-level denominator, and T04 demonstrably misses two expected unresolved fields.
- **Editable output rate:** not calculated from these raw runner JSON objects; they do not establish successful field editing and copy actions for every run.

This additional T04 output is **Partial**, despite the earlier T04 retest recorded above as Pass. The two records are separate executions; retain both rather than silently replacing one. The newly supplied T07 output is also Partial for the scope-carry-through issue described above. Re-test T04 and T07 after any relevant fix and preserve the raw outputs.


## Latest complete backend suite — 7 December 2026

After pulling the expanded-brief implementation and its regression tests, the project developer ran the focused `tests/test_ai_service_retries.py` suite and reported **8 passed**, then ran the complete backend suite and reported **90 passed, 1 warning**. The warning text, elapsed time, Python version and full command output were not supplied. This supersedes the earlier 87-test complete-suite result. No deployment was performed or required for this verification.


## Latest verification update — 7 December 2026

After the readiness-score implementation, the project developer reported the complete backend suite as **95 passed, 1 warning**. The warning text and run duration were not supplied. The developer also reported that frontend lint and build completed with no errors. These are local developer-reported checks; the readiness score still requires a successful browser analysis to verify its rendered value and blocker display.

A subsequent provider-outage handling improvement adds a distinct HTTP 503 response with a 30-second `Retry-After` header for retryable Gemini API errors. It keeps internal provider details out of the client response and tells users their request remains in the input box. The frontend now retains the last successful report if a later analysis attempt fails. The focused route-error regression tests and frontend lint/build must be run after pulling these changes; they are not yet verified.

The configured chain now includes an independent Groq provider after both Gemini models fail, when `GROQ_API_KEY` is configured. The live local fallback test is recorded below. Production configuration and deployment remain separate verification tasks.


## Latest verification update — 7 December 2026 (API error handling)

After pulling the API error-handling and report-preservation changes, the project developer reported:

- `py -m pytest tests/test_brief_route_errors.py -v` — **7 passed, 1 warning**.
- `npm.cmd run lint` — completed without errors.
- `npm.cmd run build` — completed without errors.

The backend result covers the six retryable upstream status cases (408, 429, 500, 502, 503 and 504) plus an unexpected exception case. The frontend result is a developer-reported local static check. The warning text, exact frontend output, run durations and environment versions were not supplied. These results supersede the earlier statement above that the route tests and latest frontend checks were still pending.

The browser-level failure-state behaviour (showing a safe retry message and retaining the previous successful report after a subsequent failed analysis) has not yet been manually verified. The readiness-score display also still needs a successful browser analysis. No deployment was performed for these checks.


## Browser verification — readiness score and edited-brief provenance (7 December 2026)

The project developer manually tested the local browser application with the request:

> Build a 4-page portfolio website with a gallery and contact form. Launch by 20 December 2026.

**Readiness-score display — PASS**
- Readiness score displayed: **50%**.
- Resolved applicable required fields: **3 of 6**.
- Critical unresolved blocker displayed separately: **Definition of project completion**.
- Other open decisions shown: project budget and website content ownership.
- The interface displayed the disclaimer that the score measures checklist information completeness, not project success or interpretation correctness.

**Edited-brief provenance — PASS**
- Editing Project Overview displayed the label `User-edited · not source-verified`.
- The label remained after refreshing the page.
- Copy edited brief included the user-edit warning.

These are developer-reported manual local-browser checks. Browser version, screenshots and automated browser-test output were not supplied. They verify the reported UI behaviour but do not establish production behaviour or semantic correctness of the generated analysis.


## Independent Groq fallback implementation — 7 December 2026

The backend now includes an optional Groq fallback after both the primary Gemini model and configured secondary Gemini model fail with an API error. The integration uses Groq's OpenAI-compatible `/chat/completions` endpoint in JSON-object mode, with a configurable model (`GROQ_MODEL`, default `openai/gpt-oss-20b`) and server-side key (`GROQ_API_KEY`). Groq output enters the existing Pydantic validation and deterministic post-processing pipeline.

Two mocked regression tests were added:
- Both Gemini models fail and configured Groq fallback returns a valid analysis.
- Groq is not attempted when no Groq key is configured.

**Verification status:** implementation and mocked regression tests are committed. The project developer reported the focused `tests/test_ai_service_retries.py -v` run as **12 passed**. A direct live Groq API smoke test using the configured account/key returned a successful response. The developer then restarted the backend and exercised the actual BriefLens analysis flow while both Gemini models were unavailable: the terminal showed primary Gemini retries, secondary Gemini failure, `Trying independent Groq provider`, and `POST /api/briefs/analyze ... 200 OK`. The developer also confirmed that the frontend displayed the complete analysis report. **Result: live end-to-end Groq fallback PASS**, developer-reported local verification on 7 December 2026. The request text was successfully processed through the fallback chain. This does not establish production/Render configuration or uptime. Free-tier access and limits are controlled by Groq and may change.


## Live independent-provider fallback verification (7 December 2026)

The project developer configured `GROQ_API_KEY` and `GROQ_MODEL=openai/gpt-oss-20b` in the local backend environment (the secret value was not shared or committed). A direct helper smoke test returned a successful Groq response.

The developer then restarted the local backend and submitted a real analysis through the local frontend while both Gemini models were unavailable. The backend log showed:
- Primary `gemini-3.5-flash-lite` unavailable after retries (2-second and 4-second retry delays).
- Secondary `gemini-3.8-flash` attempted and failed.
- `Trying independent Groq provider.`
- `POST /api/briefs/analyze HTTP/1.1` returned `200 OK`.

The developer confirmed that the frontend displayed the complete analysis report.

**Result: PASS — live local end-to-end failover from Gemini to Groq.** This is stronger evidence than the mocked fallback tests because the real configured Groq provider was reached through the BriefLens analysis endpoint. It is a developer-reported local test; it does not verify that the production Render environment has the Groq variables configured or that the production deployment contains this branch's code. No API key or secret value is recorded here.


## Full backend suite after Groq integration — 7 December 2026

After pulling the latest documentation commit, the project developer ran `py -m pytest` from `C:\Users\crist\brief-lens\backend`.

**Result: 104 passed, 1 warning in 0.75s.** Environment: Windows, Python 3.14.8, pytest 9.2.0. The single warning was a dependency deprecation warning from FastAPI telemetry: `opentelemetry._logs` is deprecated since version 1.46.0 and the dependency recommends `opentelemetry.logs`. No tests failed.

This is a developer-reported local full-suite result. It does not represent CI or production verification.


## Latest regression and deployment update — 7 December 2026

- The project developer reported **109 passed, 1 warning** for the complete local backend suite after adding the explicit online-payment launch-policy question regression test. Exact run duration, Python/pytest versions and warning text were not supplied.
- PR #9, `Clarify conflicting online-payment launch decision`, was merged into `fix/round2-evaluation-followups` at commit `92813b5ca80b3a49c002ba22bba4a08b75bb1777f355a326a285d07f34e4af5f`.
- Render deployment `dep-dcbftbuc6qcc73c67rl0` reached status `live` for that commit.
- Production UI retest of the restaurant conflict scenario is still required. Do not mark the new wording as production-verified until the result is observed in the live application.

## Latest production workflow tests - 8 December 2026

The project developer manually tested the deployed BriefLens application at
https://brief-lens-nine.vercel.app. The following results were observed
and reviewed from the application output.

These are developer-reported manual production tests, not independent
audits or automated browser-test results.

| ID | Scenario | Observed result | Status |
|---|---|---|---|
| T21 | Three-page photography portfolio with contact form | Both explicit requirements were confirmed with source quotes. Missing deadline, completion criteria, budget and content ownership were surfaced. Critical blockers and linked client questions were generated. Editing the brief and copying the edited brief worked. | PASS |
| T22 | Student mobile app for tracking study hours, setting goals and receiving reminders | All four explicit requirements were confirmed. Missing platform, deadline, completion criteria, budget, authentication and integration decisions were surfaced. The output generated a mobile-app deliverable and relevant questions. | PASS |
| T23 | Customer support ticket management system | Customer ticket submission, staff ticket management, weekly operational reports and automated email notifications were confirmed with source quotes. The explicit SMS exclusion was also confirmed. Six missing fields and three critical blockers were surfaced. A customer support system deliverable was generated. | PASS |

### T23 - copied checklist verification

The developer copied the generated checklist from the production interface.

The copied output retained:
- Confirmed customer ticket submission.
- Confirmed staff ticket management and processing.
- Confirmed weekly operational reports.
- Confirmed automated email notifications on ticket status changes.
- Confirmed exclusion: SMS notifications are not included in the initial scope.
- Six missing fields, with priorities.
- Three critical blockers.
- The customer support ticket management system deliverable.

**Result: PASS** for preservation of the explicit SMS exclusion in the copied checklist.

### Scope and evidence limitations

- These tests demonstrate the reported behaviour for three specific project requests; they do not establish general extraction accuracy across all project types.
- Source-quote presence was observed in the displayed output, but a complete field-by-field semantic quote-verification metric has not been calculated.
- The copied checklist was verified for T23. Copying questions for this scenario has not yet been separately verified.
- Browser console logs, network traces, screenshots and timestamped API responses were not captured as part of these checks.
- These results should not be combined with the local T01-T10 evaluation as if they were the same test run.

## Additional production workflow verification — 8 December 2026

The project developer manually exercised the deployed application at https://brief-lens-nine.vercel.app with a customer-support request and a student mobile-app request. These are developer-reported manual production observations, not independent audits or automated browser tests.

### Customer-support workflow — editing and copy actions

The developer edited the Project Overview field by appending the words "just testing". The interface displayed the provenance warning:

`[User-edited; not verified against the original request]`

The developer verified that:
- **Copy edited brief** retained the edit when pasted into Notepad.
- **Copy checklist** retained the confirmed requirements, source wording, unclear item and explanation, missing fields, blockers, deliverable and prioritised client questions.
- **Copy questions** retained all eight questions, their priorities and their linked gaps.

**Result: PASS** for these three separately exercised copy actions and the edited-brief provenance label.

### Mobile-app request — project-type routing and semantic classification

Input submitted:

> Build a mobile application for students to manage their study schedules, set reminders, track completed study hours, and view weekly progress reports. The app should work on Android and iOS. The target launch is in three months. The budget and authentication requirements are not yet decided.

**Observed correct behaviour:**
- The application identified a mobile-app deliverable for Android and iOS.
- Study schedules, reminders, completed study hours, weekly progress reports and the three-month launch target were extracted with source quotes.
- Website-specific fields such as page count, payment method and delivery/pickup did not appear in the displayed analysis.
- Missing decisions, a critical completion-definition blocker and four linked client questions were displayed.

**Observed defect — status classification:**
- "Budget requirements are not yet decided" was labelled **Confirmed**.
- "Authentication requirements are not yet decided" was labelled **Confirmed**.
- Both were also listed under Missing decisions as TBC.

This is an internally inconsistent classification. The source quote proves that the client said these decisions are undecided; it does not make the budget or authentication requirements themselves confirmed. They should remain unresolved/TBC and must not be represented as confirmed requirements.

**Result: PARTIAL.** Project-type routing and the missing-decision list behaved as expected in this test, but the contradictory Confirmed labels are a semantic-classification defect. The 50% completeness score was displayed; its calculation was not independently validated in this test.

### Evidence boundaries

These observations apply to the specific production runs above. They do not establish that all project types are routed correctly or that semantic classification is generally reliable. No screenshots, browser console logs, network traces or timestamped API responses were captured for these additional checks. A deterministic backend safeguard and regression test for explicitly undecided budget/authentication requirements were committed on `main`; subsequent fixes corrected the word-boundary matching issue. The 8 December 2026 current-status update at the top of this document records the developer-reported passing focused regression tests and production retest, superseding this earlier pending status. Treat this as evidence for the specific regression only, not proof that all semantic classification cases are correct.



## Regression fix — explicitly undecided requirements (8 December 2026)

The focused run of `backend/tests/test_ai_service_retries.py` after pulling commit `3c0c7a2` reported **14 passed, 1 failed**. The failing test was `test_explicitly_undecided_budget_and_authentication_are_not_confirmed`.

**Root cause:** the deterministic unresolved-decision regular expression used an over-escaped word-boundary token (`\\b`), so phrases such as “not yet decided” were not matched. As a result, the backend did not override the model's incorrect Confirmed labels.

**Fix committed:** `5957510` and follow-up `3d19e45` correct both ends of the pattern to use Python's actual word-boundary token (`\b`). The existing regression test checks that both budget and authentication remain **Unclear**, retain their verified source quotes, explain that the decisions are not yet settled, and remain in the Missing/TBC list.

**Verification status — superseded by the 8 December 2026 current-status update at the top of this document:** the project developer subsequently reported that the full backend suite passed **120 tests with 1 warning**, that the focused regression tests passed, and that the production mobile-app scenario was retested with both budget and authentication remaining **Unclear/TBC**. This is developer-reported evidence; the exact focused-test command/output and captured production artifacts were not supplied. The earlier pending status above is historical and must not be treated as current.


## Production smoke test — student mobile app (9 December 2026)

The developer submitted the following request through the production application:

> Build a mobile app for students to track study hours, set goals, and receive reminders.

The returned analysis was reviewed from the developer-supplied production output.

**Observed correct behaviour:**
- The project was identified as a mobile app.
- Student study-hour tracking, goal setting and reminders were marked **Confirmed**, with the matching original request as source evidence.
- Android and iOS support was marked **Confirmed**, with the matching platform statement as source evidence.
- Project deadline, definition of project completion, budget, authentication requirements and required integrations were listed as **Missing / TBC**.
- Project deadline and definition of project completion were surfaced as critical blockers.
- Five clarification questions were generated, each linked to its corresponding missing field.
- The deliverable described an Android/iOS mobile app and retained the three stated core features.
- No website-specific fields appeared in the supplied output.

**Result: PASS** for this specific production analysis output, including mobile-app routing, explicit requirement extraction, unresolved-field handling, blocker detection and question-to-gap linking.

**Evidence limitations:** This is a developer-supplied output, not an independently captured browser session. No screenshot, browser console/network trace or timestamped API response was supplied. Editing, copy actions, persistence and failure-state handling were not tested in this run. This single case does not establish general accuracy across all mobile-app requests.

## Production smoke test — e-commerce website (9 December 2026)

The developer submitted an e-commerce website request through the production application and supplied the resulting analysis for review. The original request described an e-commerce website for a clothing brand with product listings, product details, a shopping cart, online payment and customer accounts.

**Observed correct behaviour:**
- Product listings, product details, shopping cart, online payment and customer accounts were marked **Confirmed**, each with matching source wording.
- The analysis surfaced these unresolved website decisions: number of pages, additional required website features, project deadline, payment method, definition of project completion, delivery or pickup options, website-content ownership and project budget.
- The five high-priority fields (page count, required features, deadline, payment method and completion criteria) were identified as critical blockers.
- Eight relevant clarification questions were generated, and each question was linked to its corresponding missing field.
- The payment capability was correctly distinguished from the unresolved launch payment policy: online payment is a requested capability, but the exact payment method/launch policy remains to be clarified.
- The supplied output contained website-specific questions and no mobile-app-specific fields.

**Result: PASS** for this specific production analysis output, including website routing, extraction of explicit e-commerce requirements, relevant gap detection, blocker prioritisation and question-to-gap linking.

**Evidence limitations:** This is a developer-supplied production output, not an independently captured browser session. No screenshot, browser console/network trace or timestamped API response was supplied. Editing, copy actions, persistence and failure-state handling were not tested in this run. This single case does not establish general accuracy across all website requests.

## Production smoke test — general task-management software (9 December 2026)

The developer submitted a task-management software request through the production application and supplied the resulting analysis for review. The request specified task creation, assignment to team members, deadlines, progress tracking and notifications.

**Observed correct behaviour:**
- The general task-management software request and all five stated capabilities were marked **Confirmed**, with matching source wording.
- The analysis surfaced unresolved intended roles/permissions, target platform, project deadline, definition of project completion, integrations, data/storage and budget.
- The five high-priority gaps were identified as critical blockers.
- Eight relevant clarification questions were generated and linked to their corresponding missing fields.
- The output used general-software questions rather than website- or mobile-app-specific fields.

**Minor question-quality issue:** The output also marked **Core features** as missing and asked broadly which core capabilities the software should provide, despite already confirming five concrete capabilities. The gap may be intended to capture additional scope, but the question should clarify additional or more detailed capabilities rather than imply that no core features have been specified.

**Result: PASS with minor issue** for this specific production analysis output. General-software routing, explicit requirement extraction, unresolved-field handling, blocker prioritisation and question-to-gap linking behaved as expected; the generic core-features question needs refinement.

**Evidence limitations:** This is a developer-supplied production output, not an independently captured browser session. No screenshot, browser console/network trace or timestamped API response was supplied. Editing, copy actions, persistence and failure-state handling were not tested in this run. This single case does not establish general accuracy across all software requests.

## Production smoke test — vague general-software request (9 December 2026)

The developer submitted the deliberately vague request below through the production application and supplied the resulting analysis:

> Build a modern and powerful software solution quickly.

**Observed correct behaviour:**
- The request was marked **Unclear**, not Confirmed.
- The word “quickly” was not converted into an invented date; the output identified the completion date as unclear and kept Project deadline as Missing/TBC.
- Purpose, intended users/roles, core features, target platform, deadline and definition of completion were surfaced as high-priority missing fields and critical blockers.
- Integrations, data/storage and budget were also surfaced as medium-priority missing fields.
- Nine relevant clarification questions were generated, each linked to its corresponding missing field.
- No unsupported feature list, target date or budget was invented.

**Minor issue:** The Unclear reason only explains that the required completion date is unclear. It does not separately explain that “modern” and “powerful” are subjective terms requiring concrete clarification. The output avoids treating them as confirmed specifications, but could make the ambiguity more actionable by asking what design qualities or capabilities those terms mean.

**Result: PASS with minor issue** for this specific production vague-input test. Unclear classification, non-invention, gap detection, blocker prioritisation and question-to-gap linking behaved as expected; the explanation should explicitly address subjective descriptors as well as the vague timing.

**Evidence limitations:** This is a developer-supplied production output, not an independently captured browser session. No screenshot, browser console/network trace or timestamped API response was supplied. Editing, copy actions, persistence and failure-state handling were not tested in this run. This single case does not establish general accuracy for all vague requests.

## Production regression test — contradictory feature exclusion and inclusion (9 December 2026)

The developer submitted this request through the production application and supplied the resulting analysis:

> Build a task management web application with task creation, assignment and progress tracking. Do not include email notifications or payment functionality. The application must support email notifications.

**Observed correct behaviour:**
- Task creation, assignment and progress tracking were marked **Confirmed** with matching source phrases.
- Email notifications were marked **Unclear**, with both contradictory statements quoted in the explanation.
- Payment functionality was correctly retained as an explicit exclusion.

**Defects / concerns:**
- The generated deliverable nevertheless states that the application “supports ... email notifications”. This promotes an unresolved, contradictory requirement into settled scope. The deliverable should omit this capability or explicitly identify it as pending clarification.
- The analysis asks website-specific questions about page count and content ownership. Although the request calls the product a “web application”, it is a task-management software product; the applicability of generic website fields should be reviewed. The output does not establish whether the website-specific checklist is appropriate for this application type.

**Result: PARTIAL.** Contradiction detection and preservation of the explicit payment exclusion passed, but deliverable generation is inconsistent with the Unclear status of email notifications. Project-type gap selection also needs review.

**Evidence limitations:** This is a developer-supplied production output, not an independently captured browser session. No screenshot, browser console/network trace or timestamped API response was supplied. Editing, copy actions, persistence and failure-state handling were not tested in this run.

## Follow-up fixes — unresolved scope and web-application routing (9 December 2026)

Following the production contradiction test, the Round 2 branch now includes two implementation changes:

1. **Unresolved requirement scope safeguard:** a deterministic post-processing step collects requirements marked Unclear and removes their capability labels from generated deliverable descriptions and brief text fields. If removal would leave a deliverable description empty, it substitutes a neutral clarification-pending description. A regression test covers the reported email-notification contradiction so the disputed capability cannot remain in the deliverable or brief scope.
2. **Web-application classification:** the generic phrases “web app”, “web application” and “web based application” no longer force the website checklist. A task-management web application now routes to the general-software checklist; explicit “website” requests continue to route to the website checklist. Project-type regression tests were added for both cases.

**Verification status:** implementation and regression tests are committed to ui/round2-workspace-refinement. The tests have **not yet been executed** in the developer's local environment, and no production deployment or retest has occurred. Do not mark either defect fixed in production until the focused and full backend suites pass and the live contradiction scenario is retested.

### Round 2 completion checklist — 9 December 2026

- [x] Record the production e-commerce website smoke test.
- [x] Record the production mobile-app smoke test.
- [x] Record the production general task-management software smoke test.
- [x] Record the vague-request handling smoke test.
- [x] Record the contradictory email-notification scope defect.
- [x] Add deterministic post-processing to prevent Unclear capability labels from appearing in deliverable and brief scope.
- [x] Add a regression test for unresolved capability leakage.
- [x] Route generic web applications to the general-software checklist while retaining explicit website routing.
- [x] Add project-type regression tests for web applications and explicit websites.
- [x] Run the focused backend regression tests locally — developer reported **53 passed** on 9 December 2026.
- [x] Run the complete backend suite — developer reported **174 passed, 1 warning** on 9 December 2026.
- [x] Pull the latest `ui/round2-workspace-refinement` branch locally — developer confirmed completion on 9 December 2026.
- [ ] Deploy the verified branch changes to production — blocked: the Git-connected Vercel preview deployment fails at Git clone (`There was a permanent problem cloning the repo`), and the subsequent Vercel CLI preview deployment was rejected on 9 December 2026 because the team exceeded the 100-deployments-per-day quota (`api-deployments-free-per-day`; retry after 24 hours or resolve the billing/feature requirement with a team owner). Render backend is configured to deploy from `main`, not this feature branch.
- [ ] Retest the contradictory email-notification request in production and confirm the deliverable excludes the disputed capability.
- [ ] Retest the task-management web application and confirm general-software fields appear instead of website page-count/content-owner fields.
- [ ] Re-run the production e-commerce and mobile-app smoke tests to check that routing changes caused no regressions.


**Focused regression verification — 9 December 2026:** The developer reported that the focused backend regression command completed with **53 passed**. The exact command output, duration, environment details and warning count were not included in the report. This is a developer-reported local result, not independent CI verification. The complete backend suite remains pending.


**Full backend verification — 9 December 2026:** The developer reported that `python -m pytest tests -q` completed with **174 passed, 1 warning**. The warning text, duration, Python version and pytest version were not included in the report. This is a developer-reported local result, not independent CI or production verification. The focused regression run immediately preceding it was reported as **53 passed**.


## Vercel CLI deployment quota block — 9 December 2026

The developer successfully invoked the Vercel CLI from the repository root using the Windows command wrapper (`vercel.cmd`) after PowerShell blocked the `vercel.ps1` shim under the machine's execution policy. Vercel then rejected the preview deployment with `api-deployments-free-per-day`, reporting that the team exceeded **100 deployments per day** and must retry after 24 hours or have a team owner review the billing/feature requirement. This is a deployment-quota rejection, not a source build failure. Do not repeatedly retry, claim a preview deployment exists, or proceed with production promotion until the quota is available or the team owner resolves the requirement. The latest branch changes remain unverified in a deployed environment.


## Mobile-app gap regression update — 9 December 2026

After the mobile-app gap-detection changes were pulled, the developer reported the focused regression file completed with **4 passed**. The developer then reported the full backend suite completed with **178 passed, 1 warning**. The new regression coverage checks that explicitly stated app features and an exact launch date are not repeated as missing, that the remaining role gap asks about permissions rather than role existence, that explicit role-permission wording closes the gap, and that AI/checklist role labels canonicalise to one field. This is local automated evidence only; the corrected behaviour still needs a fresh production retest after the branch is deployed.
