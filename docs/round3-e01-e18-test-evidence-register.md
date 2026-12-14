# Round 3 E01–E18 test evidence register

This register separates observed evidence from untested acceptance criteria. A feature being implemented, a CI unit test passing, or a historical/manual report is not by itself an end-to-end pass.

| ID | Roadmap scenario | Current evidence/status | Evidence still required |
|---|---|---|---|
| E01 | Valid clear request | Raw T01, T04, T06 and T08 model outputs supplied; raw output alone is not an inspected pass. | Inspect current candidate UI output and verify source quotes and structured fields. |
| E02 | Vague request | Raw T02, T03, T07 and T09 outputs supplied; not independently graded. | Compare expected vs actual ambiguity handling and confirm no invented certainty. |
| E03 | Empty / whitespace | `backend/tests/test_request_validation_boundaries.py` parametrizes empty and whitespace-only requests, verifies Pydantic rejects them, and asserts the provider is not called. Automated schema/service-boundary evidence; not a browser UI test. | Verify the current hosted candidate displays a clear validation message and remains usable. |
| E04 | Malformed / unrelated input | T10 unrelated input was rejected by the shared project-term check; this is one observed rejection, not full malformed-input coverage. | Test malformed JSON-like input and unrelated prompts; inspect response and logs. |
| E05 | Very long input | `backend/tests/test_request_validation_boundaries.py` verifies 10,000 characters are accepted and 10,001 are rejected. This is backend schema-boundary evidence only. | Verify hosted UI behavior at the maximum and over-limit boundaries, including responsiveness and clear feedback. |
| E06 | Repeated submit | Not verified. | Repeat submission and inspect duplicate records, request state and race behavior. |
| E07 | Project type regression | Not verified on current candidate. | Test website, mobile app and general software; check category-specific fields. |
| E08 | Exact/partial/altered/negated quote | Provisional T01–T09 quote review added; T02 and T06 partial spans and T08 broad spans flagged. Not independent adjudication. | Test exact, partial, altered and negated examples; separately record literal substring and semantic support. |
| E09 | Edit then copy | Not verified on current candidate. | Compare copied brief, checklist and questions against latest user edits. |
| E10 | Refresh/reopen | User previously reported production save/refresh/reopen persistence working. This is manual report, not an attached test artifact. | Retain dated clean-session evidence against the exact release candidate. |
| E11 | Network interruption | PR #40 commit `55c7ff82f47b5af7f856ff79b1251a38d9186a12ff98fe28aa363af68a7bcd29`; CI run `49080007200` passed. Route test simulates an upstream `requests.Timeout` and verifies safe HTTP 502 with no provider diagnostics. This is a server-side timeout simulation, not a browser network interruption. | Interrupt browser network during save/analyse; verify recoverable UI error and preserved input against the release candidate. |
| E12 | Provider timeout/quota | Current candidate adds `backend/tests/test_gemini_validation_retry.py` for transient Gemini 503 errors and configured same-provider fallback-model selection; `backend/tests/test_brief_route_errors.py` verifies transient provider statuses map to retryable 503 with `Retry-After`. `backend/tests/test_ai_provider_reliability.py` covers bounded retry behavior. These are mocked provider tests; production provider configuration and real quota behavior remain unverified. | Verify deployed provider configuration and a controlled hosted failure/recovery path without exposing credentials or consuming unnecessary quota. |
| E13 | Malformed provider JSON | `backend/tests/test_gemini_validation_retry.py` directly tests invalid JSON, one correction retry, and fail-closed behavior when the second response is still invalid. It also tests transient provider failure selecting the configured fallback model. Automated mocked-provider evidence; not a live provider test. | Confirm the latest tests pass on the release SHA; verify hosted behavior and safe user-facing errors. |
| E14 | Database unavailable | `backend/tests/test_brief_routes.py` includes a mocked storage failure mapped to retryable HTTP 503 without leaking internal details. PostgreSQL-backed save/reopen/edit/history/restore/PDF and reply/concurrency tests run against the CI PostgreSQL service. These establish database integration behavior, not an actual database outage/recovery. | Test controlled DB outage and recovery against an isolated database; verify no false save success and redacted logs. |
| E15 | Concurrent stale update | PR #40 head `80b195f0` adds route-level stale PATCH/restore protection and a restore race regression; CI run `49078740414` passed backend tests. Production two-session test is not done. | Test two browser sessions against same project; confirm stale save receives conflict and latest data remains intact. |
| E16 | PDF export failure | `backend/tests/test_brief_routes.py::test_pdf_export_failure_returns_generic_server_error_without_leaking_details` forces PDF generation to fail and checks the generic error response. PostgreSQL lifecycle coverage separately checks successful PDF export. Automated API evidence; browser recovery and continued saved-project availability should still be checked on the hosted candidate. | Verify hosted UI error/retry behavior and confirm the saved project remains available after an export failure. |
| E17 | Authentication failure | PR #40 adds cross-project token-isolation coverage across read, update, reconcile, versions, restore, export and delete; CI run `49078740414` passed. This is automated route evidence, not a live production test. | Test unauthorized project access and cross-project isolation on the release candidate. |
| E18 | Mobile + keyboard | Not verified on current candidate. | Test 390×844, keyboard-only core journey, visible focus, Enter/Space, no trap and 200% zoom. |

## Raw T01–T10 run provenance

- Run timestamp: 2026-12-12T06:26:45.509851+00:00
- Model: gemini-3.8-flash
- Cases: 10; completed: 9; expected rejection: 1; errors: 0
- T10 was rejected by the same project-term check used by POST /api/briefs/analyze.
- Raw model output is not a labelled pass/fail result. T01–T10 provisional annotations are in:
  - `docs/round3-bl06-gap-adjudication-t01-t10-provisional.csv`
  - `docs/round3-bl06-quote-adjudication-t01-t10-provisional.csv`
- Expected-gap annotations are provisional and prompt-derived. Do not calculate or publish gap coverage until independent reviewers freeze the expected applicable-gap denominator.
- Quote review is provisional. Model `quote_found` status is not semantic validation.

## Latest reliability CI evidence (PR #40)\n\n- PR #40 head: `55c7ff82f47b5af7f856ff79b1251a38d9186a12ff98fe28aa363af68a7bcd29`.\n- Workflow run: `49080007200` (run 423), completed successfully.\n- Backend tests, scope-conflict evidence generation, payment-conflict evidence generation, frontend lint and production build: passed.\n- This run validates the new route-level timeout and malformed-provider failure tests. It does not establish browser-level network recovery, provider quota/fallback behavior, direct JSON-correction retry behavior, or a live database outage/recovery.\n\n## Latest SCV3 evaluator correction and CI evidence

- PR #41 head: `5e9798b7661e835e1a831b7bcac6af45b6129d7c5b9ac17da24f83f427060543`.
- Workflow run: `49079608898` (run 420), completed successfully.
- Backend tests: passed; frontend lint and build: passed; scope-conflict, payment-conflict and SCV3 evidence generation/upload: passed.
- Artifact: `scv3-candidate-evaluation-68c22f2699fb1d1c9dbe60f8d1382cd1f010f37b719e2508750df666c8bd445d` (artifact ID `16660714890`).
- Evaluation environment: GitHub Actions; runner build SHA: `68c22f2699fb1d1c9dbe60f8d1382cd1f010f37b719e2508750df666c8bd445d`.
- The runner correction now invokes the scope detector for S01–S04. All four produced their expected field detections in this run.
- SCV3 candidate: 38 total; 12 evaluated; 26 unsupported. Evaluated: 4 scope positives and 8 negative controls. Dates (5), ordering/payment/delivery (6), authentication/access (4), integration/platform (4), client-reply (5), and two additional scope cases remain unsupported.
- Field-level conflict precision: 4/4 = 100%; recall: 4/4 = 100%; F1: 100%.
- Case-level confusion: TP 4, FP 0, FN 0, TN 8; case-level FPR: 0/8 = 0%.
- These metrics apply only to the four supported scope-positive cases and eight negative controls. They are a tuned diagnostic retest, not an unbiased holdout or broad real-world accuracy claim. Labels have not yet been independently adjudicated.
- Separate reliability CI on PR #40 head `80b195f0fd62718e17061576e60ffd3a5d845bfd6292129ce61a42166e7f67ab`: run `49078740414`; backend tests, frontend lint and build passed. This is not a production deployment.
- CI success does not imply E01–E18 end-to-end acceptance.

## Release gate status

- G4 remains open: independently labelled SCV3 and valid gap/quote denominators are outstanding.
- G5 remains open: E03–E07 and E11–E14 require current evidence; E15/E16 have only partial coverage.
- G6 remains open: mobile, keyboard, zoom and first-use usability evidence required.
- G7 remains open: final clean-clone/setup, privacy/security disclosures and accurate final submission documentation still need release-candidate review.
- G8 remains open: final URL, PDF, contribution confirmations and organiser submission-integrity checks must be verified.

Do not mark any row PASS until the stated evidence is captured against the exact release candidate.


## Exact candidate CI run — 14 December 2026

- Candidate commit: `89ad64b18fcd7d6fa2007cc4c0cff41179e93635d77ffa5e0bd78717d1ee43bf`.
- GitHub Actions workflow run: `49226516027` (run #494), event `push`; conclusion: **success**.
- Backend: **282 passed, 1 warning** in 2.15 seconds. The workflow used a PostgreSQL 16 service container; the PostgreSQL project-store integration test was therefore eligible to run.
- Frontend: `npm ci`, `npm run lint`, and `npm run build` all passed. The build generated the production Vite bundle.
- Evidence artifacts generated and uploaded: scope-conflict evaluation, payment-conflict evaluation, and SCV3 candidate evaluation. Artifacts are attached to run #494 and are named with the candidate SHA.
- This is automated CI evidence for commit `89ad64b`. Subsequent commits `4e750ad` and `934047b` update documentation only; a new CI run is being triggered for the latest candidate HEAD.
- CI success does not turn manual or production acceptance rows into PASS. The E01–E18 register remains scoped to its stated evidence requirements.


## Latest exact candidate CI and deployment — 14 December 2026

- Candidate commit: `1e5f85c8909b4ea3ffea429cc1d16bda364b468d1d505e53b02fc6bb78b28c6b`.
- GitHub Actions run: `49227115536` (run #500), event `push`; conclusion: **success**.
- Backend: **282 passed, 1 warning** in 1.81 seconds. PostgreSQL 16 service container was available during the backend job.
- Frontend: `npm ci`, `npm run lint`, and `npm run build` passed.
- Scope-conflict, payment-conflict and SCV3 candidate evaluation artifacts were generated and uploaded.
- Candidate Vercel preview and Render backend deployments were both reported READY/live from this same SHA. The preview returned HTTP 200; its built JavaScript referenced the candidate API host, not the production API host or localhost.
- These results cover automated CI and deployment alignment only. E01–E18 manual acceptance requirements, independent labels, semantic quote support, final gap coverage, mobile/keyboard testing and live user journeys remain separate gates.


## Latest candidate documentation HEAD CI — 14 December 2026

- Candidate SHA: `0f62c32dd2f166a750a10bc21b616d3aefac69af85eb5543eb21eecc1f5a11aa`.
- GitHub Actions run #501 (`49227443442`): **success**.
- Backend: **282 passed, 1 warning** in 3.19 seconds; PostgreSQL 16 service container available.
- Frontend lint and production build passed.
- Scope-conflict, payment-conflict and SCV3 artifacts were generated and uploaded.
- Vercel preview is READY on this SHA. Render's latest confirmed live deploy remains SHA `1e5f85c`; the subsequent documentation-only deploy at `445fa74` has built successfully but remains `update_in_progress`. Do not call the latest Render SHA live until a deploy-ended success event is observed.
- This CI run does not close any of the outstanding manual E01–E18 checks or independent benchmark adjudication.


## Latest candidate PostgreSQL API acceptance CI — 14 December 2026

- Candidate commit: `a62840530ab8ef2d98e88502da9559de157ea2b6dd800497aa6f745c936abc53`.
- GitHub Actions run #524 (`49247022935`): **success** on branch `round3/100-point-candidate`.
- Backend: **287 passed, 1 warning**. The workflow initialized its PostgreSQL 16 service container and completed the full backend test suite.
- Frontend: `npm test`, lint and production build passed.
- Evidence added in this commit: PostgreSQL-backed API save → reopen → edit → version history → restore → PDF export lifecycle; PostgreSQL-backed client reply reconciliation, history persistence, and rejection of a second reply to a now-closed gap without overwriting the first answer.
- The tests use unique project data and delete their projects in `finally` cleanup.
- This improves automated PostgreSQL route coverage for BL-03 and BL-04. It is not a browser E2E test, a live production test, or proof of concurrent browser-session behavior on production.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49247022935


## Latest candidate PostgreSQL concurrency acceptance CI — 14 December 2026

- Candidate commit: `3516336692598b5af168f192c5cc866692dd3575afec85ef09732953e7222949`.
- GitHub Actions run #528 (`49247678572`): **success** on branch `round3/100-point-candidate`.
- Backend: **288 passed, 1 warning**. The workflow provided `TEST_POSTGRES_URL` backed by its PostgreSQL service container.
- Frontend: CI job passed.
- Added PostgreSQL API concurrency test forces two client-reply requests to read the same project version before either write. Exactly one reconciliation succeeds (HTTP 200), the competing stale write receives HTTP 409, and the persisted project contains one response and one new version.
- This is deterministic API-level concurrency evidence against CI PostgreSQL. It is not a live production concurrency test or browser multi-session test.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49247678572


## Latest candidate PostgreSQL security and stale-edit acceptance CI — 14 December 2026

- PostgreSQL project-token isolation commit: `c980881adcfc219803f372231464241f9cd7c8e82273bae415c81d50d2ab8223`; GitHub Actions run #530 (`49248171261`): **success**.
- Backend: **289 passed, 1 warning**; frontend job passed.
- The added PostgreSQL API test verifies a token belonging to one project cannot read, edit, list versions, restore, export PDF, or delete another project. The legitimate token can still read its own unchanged project.
- Stale whole-project edit commit: `ba05b0802f32577813e8f325b244e28fe8720a7b4db1915f7d6eb3e928b5d709`; GitHub Actions run #531 (`49248373043`): **success**.
- Backend: **290 passed, 1 warning**; frontend job passed.
- The stale-edit test verifies that a version-1 edit is accepted once, a second write using expected version 1 receives HTTP 409, and persisted version 2 plus its accepted data remain unchanged. Version history remains [2, 1].
- These are automated API-level tests against the CI PostgreSQL service, not live production or browser multi-session tests.
- Workflows: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49248171261 and https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49248373043


## Latest candidate CI and release boundary — 14 December 2026

- Candidate documentation/audit commit: `d5b51e01ee7597f86f21e1f4fa56a6159e93744c689f8834acf12ada4d51189c`.
- GitHub Actions run #533 (`49248705528`): **success**; backend **290 passed, 1 warning**; frontend job passed.
- This run validates the candidate branch's current backend/frontend CI after the PostgreSQL project-token isolation and stale whole-project update tests. The underlying PostgreSQL API tests are recorded under CI #530 and #531 above; CI #533 is the subsequent full candidate run.
- Pull request #49 remains **open and draft** against `round3/neon-main-integration`; it is not merged. Production remains untouched.
- This automated CI result does not close manual browser E2E, current deployment/API/database alignment, independent SCV3 annotation, semantic quote adjudication, final gap-coverage measurement, accessibility walkthrough, participant usability testing, or member-confirmed contributions.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49248705528

## SCV3 runner coverage boundary — source audit

- `backend/scripts/evaluate_scv3.py` parses 38 rows from `docs/SCV3-labelled-benchmark.md`, but currently enables adapters for only 12 explicitly listed case IDs and reports the other 26 as unsupported.
- The runner explicitly labels its output a tuned diagnostic retest, not an unbiased holdout. It also states that labels are not independently adjudicated and that semantic quote correctness and gap coverage are not measured by this runner.
- The 38-row dual-review CSV still has blank reviewer/adjudication fields. Do not convert its proposed labels into independent ground truth or publish a general accuracy claim.
- Next BL-05/BL-06 gate: obtain two independent reviewers' decisions, adjudicate disagreements, then run the frozen dataset on a recorded candidate SHA. Until then, SCV3 semantic quality and final gap coverage remain **not measured**.


## BL-06 adjudicated-metric tooling — 14 December 2026

- Added `backend/scripts/evaluate_adjudicated_quality.py` to calculate semantic quote support and missing-gap coverage from independently adjudicated CSV rows.
- Quote metrics use the explicit `ADJUDICATED` status and adjudicated semantic-support label; literal substring presence is reported separately and is not treated as semantic support.
- Gap metrics use case-field instances, report covered/missed/false-positive fields, and exclude pending/unlabelled rows. Empty adjudication produces no accuracy percentage.
- Regression tests cover disagreement between literal presence and semantic support, field-level misses/false positives, repeated fields across different cases, and pending-label exclusion.
- CI #541 (`49250639095`) completed successfully: backend **295 passed, 1 warning**; frontend checks passed.
- This closes the evaluator/tooling implementation gap only. The provisional T01–T10 reviewer rows remain unadjudicated; no semantic quote accuracy or gap coverage result is claimed until two reviewers complete and resolve the annotations.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49250639095

## BL-07 / E03 and E05 request-validation boundaries — 14 December 2026

- Added request-boundary tests for empty input, whitespace-only input, trimming before provider invocation, the 10-character minimum and 10,000-character maximum.
- The whitespace/empty tests assert provider analysis is not called when schema validation rejects the request.
- CI #542 is pending at the time of this register update; do not mark the boundary tests passed until that run completes.


## BL-07 request-validation boundary tests — 14 December 2026

- CI #543 (`49250960800`) passed: backend **303 passed, 1 warning**; frontend checks passed. This run included empty/whitespace request rejection, trimming, and min/max length boundary tests.
- The later CI #546 (`49251277126`) passed on candidate SHA `5716d3bb2d335cf7fc4c36396a708139c9502dfd05d7a27ea1601e89522c4317`: backend **303 passed, 1 warning**; frontend tests **11 passed**, lint passed and Vite production build passed.
- CI #546 includes keyboard skip-navigation regression tests and source-level guards for visible focus styling, document language, responsive viewport and reduced-motion support.
- Frontend accessibility tests are source-level regression guards only. They do not establish actual screen-reader usability, keyboard-only completion, contrast compliance, WCAG conformance, or mobile device behavior.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49251277126


## Scope detector clause-order regression and exact candidate CI — 14 December 2026

- Candidate application commit: `b727e68d72d89b0d50ff8c47e9852b7821cb29f9017a844eff359e27df8a9e35`.
- GitHub Actions run #553 (`49252542603`): **success** on the exact candidate application commit.
- Backend: **304 passed, 1 warning**. Frontend job passed.
- Regression: a negated-first instruction ("Online ordering must not be included") followed by a positive "Online ordering is required" must produce one conflict with the correct source clauses. The detector now excludes negative clauses from positive matching and recognizes explicit "is/are required" phrasing.
- Scope-conflict diagnostic artifact: 25 cases, precision **100%**, recall **100%** on that labelled diagnostic set. Payment-conflict diagnostic artifact: 7 cases, precision **100%**, recall **100%** on that labelled diagnostic set. These are tuned diagnostic results, not independent or broad accuracy evidence.
- SCV3 artifact: 38 inputs executed; 12 scored by explicit adapters and 26 marked diagnostic-unsupported. Reported 100% precision/recall/F1 applies only to the 12-case supported subset; it does not establish full 38-case coverage or general semantic accuracy. Candidate labels remain pending independent adjudication.
- CI workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49252542603
- This run validates the application commit above. Subsequent documentation commits require their own CI run; production and deployment alignment are not implied.


## Documentation/audit validation — CI #555 — 14 December 2026

- Documentation/audit commit: `370196f30d7db260ef1d8d6d220356bb3a85048d00e2db00310629d6c5932130`.
- GitHub Actions run #555 (`49252823858`): **success** on that exact commit; frontend and backend jobs both passed.
- Backend: **304 passed, 1 warning** (FastAPI telemetry deprecation warning).
- Frontend: **11 tests passed**, ESLint passed, Vite production build passed.
- This validates the repository state containing the CI #553 scope-conflict correction and the evidence/audit documentation. It does not constitute production deployment, browser E2E, manual accessibility, or independent benchmark adjudication.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49252823858


## Documentation/evidence-register validation — CI #557 — 14 December 2026

- Documentation commit: `4c12798f4ec55541e8aebf99958ae23caf7dc57930ba7771c414210e647c2907`.
- GitHub Actions run #557 (`49253096463`) passed on that exact commit; backend and frontend jobs both passed.
- Backend: **304 passed, 1 warning**. Frontend: **11 tests passed**, ESLint passed, Vite production build passed.
- The run includes the scope-conflict ordering fix and the evidence/audit documentation. It is candidate CI evidence, not a live deployment or browser acceptance result.
- CI #556 was cancelled when #557 superseded it and is not counted as a pass.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49253096463

## BL-07 provider, storage and PDF failure regression acceptance — CI #565 — 14 December 2026

- Candidate commit: `703b0b9439746e65aa5e65ab1dbeb0f00ccaa7703a123132496b9e0762fb322a`.
- GitHub Actions run #565 (`49255498217`): **success** on `round3/100-point-candidate`; backend and frontend jobs both passed.
- Backend: **307 passed, 1 warning**. Frontend job passed.
- This run includes provider cooldown/retry boundary tests, connection-timeout behavior, and route-level tests for PDF export failure and project-storage failure. Error responses are checked for internal-detail leakage.
- The single backend warning is a FastAPI/OpenTelemetry deprecation warning. It did not fail the suite.
- This is candidate CI evidence only. It does not establish production deployment acceptance, live provider availability, or end-to-end browser recovery.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49255498217


## Evidence-register correction — 14 December 2026

A source-level audit of the current candidate test files found automated coverage that was not reflected in several earlier E01–E18 rows. E03, E05, E12, E13, E14 and E16 have therefore been updated above. These updates distinguish mocked/schema/API tests from hosted browser acceptance. They do not mark those scenarios as end-to-end PASS.

Latest candidate test changes are on SHA `85bb999c4793ae2e3c7d7cc41bcbfb0650e04dcee9a72f822f98c07be862da75`; GitHub Actions run #573 (`49258706308`) was queued when this register correction was prepared. Do not treat this SHA's CI as successful until the workflow completes.
