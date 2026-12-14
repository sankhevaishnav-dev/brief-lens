# Round 3 implementation audit — 14 December 2026

## Scope and evidence standard

This is a source/configuration audit of candidate branch `round3/100-point-candidate`; the latest documentation commit at this update is `0f62c32dd2f166a750a10bc21b616d3aefac69af85eb5543eb21eecc1f5a11aa`. It is not a live user test, independent benchmark adjudication, WCAG audit, or production security assessment. Findings below distinguish implementation visible in the repository from evidence that still requires a human-run check.

## Deployment alignment

| Item | Observed value | Status |
|---|---|---|
| Candidate branch HEAD at this audit update | `0f62c32dd2f166a750a10bc21b616d3aefac69af85eb5543eb21eecc1f5a11aa` | Verified from GitHub branch record |
| Candidate Vercel preview | `https://brief-lens-git-round3-100-point-candidate-viper-15d8.vercel.app` | READY on current HEAD; alias returned HTTP 200; bundle references candidate API host |
| Candidate Render deployment | Latest confirmed live: `dep-dcfoojo473hc73dbbgd0` on `1e5f85c`; later deploy `dep-dcfope0473hc73dbe6q0` targets `445fa74` | Earlier deployment is live; newer documentation-only deployment built successfully but remains `update_in_progress` |
| Latest full CI evidence | GitHub Actions run #501 (`49227443442`) passed on commit `0f62c32dd2f166a750a10bc21b616d3aefac69af85eb5543eb21eecc1f5a11aa`: 282 backend tests passed (1 warning), frontend lint/build passed, and scope/payment/SCV3 artifacts uploaded | Passed on current candidate HEAD |
| Earlier CI evidence | Run #49149472081 on commit `469d2ba165fa4f560fa9572fe7bd55f17db6746cc5253028e8e24dc319593524` | Superseded by run #494 for the candidate code |
| Production deployment | Not changed in this work | Deliberately untouched |

The latest commits after `1e5f85c` update documentation only; they do not change application code. Run #501 validates the current candidate HEAD.

## BL-03 / BL-04 — saved projects and client-reply history

Source review covered `frontend/src/App.jsx`, `backend/app/routes/briefs.py`, `backend/app/services/project_store.py`, `backend/app/services/pdf_export.py`, and their associated route, store, and PDF tests.

Implemented paths visible in source:

- Create, retrieve, update and delete saved projects through the backend API.
- Store project access-token references in browser-local workspace state; cloud retrieval uses the `X-Project-Token` header.
- Persist edited brief fields and deliverables with the saved project.
- Reconcile a client reply against a linked open gap and preserve the prior answer/version context.
- List and restore version snapshots; stale-version writes are rejected by the backend.
- Export the saved project with current brief data and client replies as a PDF.
- Preserve a browser-local draft and surface a local-storage failure message.

Evidence boundary: automated tests and source inspection support implementation coverage. They do not prove a fresh end-to-end journey against the currently deployed candidate API. The candidate Render service was reported live, but a complete authenticated create → edit → reply → version restore → PDF browser journey was not executed as part of this audit. Keep the production/manual claims scoped to the evidence already recorded in the submission documents.

## BL-05 / BL-06 — benchmark, quote validity and gap coverage

- The SCV3 benchmark specification contains 38 cases. The current runner evaluates 12 explicitly enabled cases and reports the remaining 26 as unsupported; unsupported cases are not passes.
- The SCV3 candidate labels still require independent second-review/adjudication. The repaired dual-review CSV has one header plus 38 case rows, with reviewer decisions left blank.
- `backend/app/validator/quote_verifier.py` uses exact substring matching. `quote_found` means the supplied text occurs in the request; it does not establish that the quote semantically supports the extracted requirement.
- `backend/app/services/quality_metrics.py` reports quote-presence and expected-gap overlap with explicit numerators and denominators. It does not calculate human-adjudicated semantic entailment.
- The T01–T09 quote and gap annotations in the provisional BL-06 files are explicitly marked `PROVISIONAL_NOT_INDEPENDENT`; reviewer fields are blank. T10 is an expected rejection and not applicable to generated-output scoring.
- The provisional gap overlap must not be reported as a final gap-coverage score. The earlier 47/50 figure was withdrawn after an applicability mismatch was found in design-preference expectations. Current gap coverage remains **not measured** until the raw run is reproduced on the updated detector and the expected-gap denominator is independently reviewed.
- The quote-adjudication template and gap-adjudication template are available for reviewers. Do not fill reviewer fields or convert provisional judgments into independent evidence without the reviewers.

## BL-09 — mobile and accessibility source review

Positive implementation evidence:

- Responsive layout rules exist for multiple breakpoints, including narrow mobile widths; the document viewport supports a 320px minimum body width.
- Reduced-motion preferences are handled for major transitions and the analysis-progress animation.
- Form controls inspected in the workspace have associated labels or explicit screen-reader-only labels.
- Interactive controls use native buttons, links, textareas and checkboxes.
- Focus-visible outlines are defined for buttons, text inputs, selects and links.
- Dynamic save, error and analysis states use status/alert live-region semantics; the completeness indicator exposes progressbar semantics and its numeric value.

Remaining checks and risks:

- No automated accessibility test runner or axe-style dependency is present in the frontend package manifest.
- No dated keyboard-only walkthrough, screen-reader check, contrast measurement, or intended-user test is evidenced by this source audit.
- Several secondary labels and metadata styles are authored at approximately 8–12px. Check legibility at 320px and browser zoom; visual source review cannot establish contrast ratios.
- Manually verify focus order, focus visibility, mobile overflow, touch target size, zoom/reflow, error recovery, and the version-restore/delete confirmation experience in a real browser.
- Do not claim WCAG conformance or completion of a formal accessibility audit until those checks are performed and recorded.

## BL-10 to BL-14 — documentation and demo readiness

The repository contains README, architecture, testing, evaluation, contribution, completion-guide and demo-script documents. The demo script itself warns that production journeys and live availability must be freshly checked before presentation and that historical observations must not be represented as general accuracy evidence.

Open evidence dependencies:

1. Attach or explicitly declare unavailable the original raw T01–T10 model-run JSON; case summaries are not a substitute for the raw artifact.
2. Obtain independent reviewers' completed SCV3, quote-support and applicable-gap decisions.
3. Re-run the T01–T10 evaluation on a recorded commit and preserve the raw output.
4. Record actual dated keyboard/mobile walkthrough observations; report no user study if none is conducted.
5. Have each team member confirm their actual Round 3 contribution. Existing role allocation is not proof of completed work.
6. Capture authentic screenshots/recordings of the deployed user journeys and verify the demo build immediately before presenting.
7. Run CI on the exact candidate HEAD and confirm the Vercel/Render candidate deployments still point to the intended source commit.

## Release decision

**Candidate source/deployment alignment:** verified for the documentation-repair commit.

**Application code CI on exact HEAD:** pending.

**Independent benchmark adjudication:** pending.

**Semantic quote accuracy and final gap coverage:** not measured.

**Formal accessibility audit / user study:** not evidenced.

**Production release:** not approved by this audit. Keep production unchanged until the remaining evidence gates are satisfied.


## CI follow-up

The candidate branch CI workflow was updated to include `round3/100-point-candidate` in its push trigger. This closes the prior gap where candidate-branch pushes did not independently trigger the full suite. The workflow ran successfully on `89ad64b`; documentation commits after that SHA trigger another run. See `docs/round3-e01-e18-test-evidence-register.md`.


## Latest deployment verification

On candidate SHA `1e5f85c8909b4ea3ffea429cc1d16bda364b468d1d505e53b02fc6bb78b28c6b`, Vercel reported the branch preview READY with the expected candidate alias. The alias returned HTTP 200 and the built JavaScript contained `brief-lens-candidate-api.onrender.com`, not the production API host or localhost. Render reported the candidate API deployment live from the same SHA. This verifies build/deployment source alignment; it does not replace an authenticated browser journey or a live database write/read smoke test.


## Current Render deployment status

The candidate backend's last confirmed successful deployment is `1e5f85c`. A subsequent documentation-only deployment for `445fa74` completed its build phase but has not emitted a successful `deploy_ended` event; Render still reports `update_in_progress`. The latest candidate commit `0f62c32` changes only the demo script after that. Do not describe the newer Render deployment as live until Render confirms it.


## PostgreSQL-backed API acceptance follow-up — 14 December 2026

- Candidate HEAD: `a62840530ab8ef2d98e88502da9559de157ea2b6dd800497aa6f745c936abc53`.
- GitHub Actions run #524 (`49247022935`) completed successfully: backend **287 passed, 1 warning**; frontend tests, lint and production build passed.
- The backend workflow initialized its PostgreSQL 16 service container. New API-level integration tests exercise save/reopen/edit/version-history/restore/PDF export and client-reply reconciliation with closed-gap conflict protection against PostgreSQL.
- BL-03 automated PostgreSQL API lifecycle coverage is now evidenced by CI. BL-04 automated PostgreSQL reply-reconciliation/history/closed-gap coverage is now evidenced by CI.
- Remaining evidence boundary: no live browser E2E journey, no two-browser production concurrency test, no manual usability/accessibility walkthrough, and no independent SCV3/semantic quote/gap adjudication is established by this run.
- Production remains unchanged; this is candidate-branch CI evidence only.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49247022935


## PostgreSQL security and stale-edit follow-up — 14 December 2026

- CI #530 (`49248171261`) passed on commit `c980881adcfc219803f372231464241f9cd7c8e82273bae415c81d50d2ab8223`: backend **289 passed, 1 warning**; frontend passed. The PostgreSQL project-isolation test verifies cross-project token denial for read, edit, version listing, restore, PDF export and delete, while confirming the legitimate project remains unchanged.
- CI #531 (`49248373043`) passed on commit `ba05b0802f32577813e8f325b244e28fe8720a7b4db1915f7d6eb3e928b5d709`: backend **290 passed, 1 warning**; frontend passed. The PostgreSQL stale-edit test confirms expected-version conflict handling (HTTP 409) and preservation of the accepted version/data.
- These extend automated BL-04/BL-07 API reliability evidence. They do not establish browser E2E, production concurrency, independent benchmark correctness, semantic quote support, manual accessibility, or user-study completion.
- Evidence register: `docs/round3-e01-e18-test-evidence-register.md`.
- Production remains unchanged and the candidate PR remains unmerged.


## Candidate follow-up — request validation and accessibility source checks (14 December 2026)

This section supersedes earlier "latest CI" statements above where those statements name the earlier run #501 or earlier 282-test count. It does not retroactively change the audit's deployment observations or turn source checks into manual acceptance evidence.

- Candidate application commit under test: `5716d3bb2d335cf7fc4c36396a708139c9502dfd05d7a27ea1601e89522c4317`.
- CI #546 (`49251277126`) passed on that exact SHA: backend **303 passed, 1 warning**; frontend **11 tests passed**, lint passed and Vite production build passed.
- Added backend request-validation tests for empty and whitespace-only input, no provider invocation after schema rejection, trimming before provider invocation, the 10-character minimum and 10,000-character maximum.
- Added a keyboard skip link from the document's first interactive content to the workspace landmark. Its focus state is visible, with an explicit outline.
- Increased mobile minimum target height for saved-project controls and report navigation links.
- Added frontend source-level regression tests for the skip-link destination and focus visibility, existing global focus-visible rules, document language, responsive viewport, and reduced-motion CSS.
- These tests are guards against source regressions. They do not prove the rendered experience with assistive technology, touch target geometry in every viewport, contrast ratios, zoom/reflow behavior, or WCAG conformance.
- Manual BL-09 checks still required: keyboard-only flow through analysis, saved project open/delete, version restore, client-reply reconciliation and export; screen-reader announcements and landmarks; 200% zoom/reflow; actual mobile viewport and touch operation; contrast measurement.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49251277126

## Updated release/evidence boundary

The latest application-code CI evidence above is tied to SHA `5716d3b`. Subsequent evidence-register and audit-documentation commits trigger fresh CI and must not be described as tested until their own workflow run completes. The current candidate preview/API deployment source SHAs have not been re-verified by this source-only follow-up. Production remains unchanged and PR #49 remains unmerged.


## Scope-conflict regression and current candidate CI — 14 December 2026

- Application commit `b727e68d72d89b0d50ff8c47e9852b7821cb29f9017a844eff359e27df8a9e35` passed GitHub Actions run #553 (`49252542603`): backend **304 passed, 1 warning**; frontend job passed.
- The regression covers a negative scope clause appearing before an explicit positive "is required" clause. The implementation rejects negative clauses as positive evidence and recognizes explicit required phrasing. Two preceding CI runs failed this regression; the final escaping correction is the change validated by #553.
- Scope-conflict diagnostic report: 25 cases, precision/recall 100% on that diagnostic set. Payment-conflict report: 7 cases, precision/recall 100% on that diagnostic set. These are tuned diagnostic results and not independent benchmark or general accuracy claims.
- SCV3 report executed all 38 input rows, scored 12 supported cases and marked 26 unsupported. Its reported 100% precision/recall/F1 is restricted to the 12-case supported subset. Independent adjudication remains outstanding.
- CI generated and uploaded scope-conflict, payment-conflict and SCV3 JSON artifacts. Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49252542603
- This confirms application-code CI for the exact application SHA above. The audit-documentation commit itself will trigger a new run. Candidate deployment alignment, browser E2E, manual accessibility, independent benchmark review and production release are not established by this CI.


## Documentation/audit validation — CI #555 — 14 December 2026

- Documentation/audit commit: `370196f30d7db260ef1d8d6d220356bb3a85048d00e2db00310629d6c5932130`.
- GitHub Actions run #555 (`49252823858`): **success** on that exact commit; frontend and backend jobs both passed.
- Backend: **304 passed, 1 warning** (FastAPI telemetry deprecation warning).
- Frontend: **11 tests passed**, ESLint passed, Vite production build passed.
- This validates the repository state containing the CI #553 scope-conflict correction and the evidence/audit documentation. It does not constitute production deployment, browser E2E, manual accessibility, or independent benchmark adjudication.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49252823858


## Documentation/evidence-register validation — CI #557 — 14 December 2026

- Documentation commit: `4c12798f4ec55541e8aebf99958ae23caf7dc57930ba7771c414210e647c2907` (updates this audit after CI #555).
- GitHub Actions run #557 (`49253096463`) passed on that exact commit; both backend and frontend jobs completed successfully.
- Backend: **304 passed, 1 warning** (FastAPI telemetry deprecation warning).
- Frontend: **11 tests passed**, ESLint passed, Vite production build passed.
- This validates the documentation/audit commit and the candidate source state included in it. It does not prove a fresh Render/Vercel deployment, authenticated browser journey, manual accessibility acceptance, or independent benchmark adjudication.
- CI #556 (`49253086253`) was cancelled by the newer run and is not counted as evidence.
- Workflow: https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49253096463
- Production remains unchanged; PR #49 remains unmerged.


## Candidate deployment/source-alignment verification — 14 December 2026

- Render candidate service `brief-lens-candidate-api` (`srv-dcfeodvb9u1s739b1ogg`) is configured to track `round3/100-point-candidate`; automatic deploy is disabled.
- Manually triggered Render deploy `dep-dcfrcig473hc73dk68cg` completed with status `live` on commit `5f122f877bd1bb8bb274ef873c2f91124e91b4c9f46b0b7fb2224557f8a7e9b3`.
- Render app logs for this rollout show application startup complete, Uvicorn listening on port 10000, Render reporting the service live, and `GET /` returning `200 OK`. The platform's `HEAD /` probe returned `405`; the subsequent GET returned 200. No claim is made that this is a full authenticated end-to-end smoke test.
- Vercel candidate preview alias `brief-lens-git-round3-100-point-candidate-viper-15d8.vercel.app` resolves to READY deployment `dpl_AQj8x6r2mDw1N3YY1R74A3e1a7F2`, source commit `b727e68d72d89b0d50ff8c47e9852b7821cb29f9017a844eff359e27df8a9e35`.
- GitHub compare between Vercel's commit and branch head `5f122f8` reports six commits ahead and only two changed files: `docs/round3-e01-e18-test-evidence-register.md` and this implementation audit. No frontend/backend application source changed in that delta; the preview's application code is therefore aligned, while its docs snapshot is older.
- CI #559 (`49253574608`) passed on Render's deployed commit `5f122f8`. Production remains untouched; PR #49 remains unmerged.


## Current candidate status addendum — 14 December 2026

This addendum supersedes older deployment and CI snapshots above where they conflict. It records the latest verified candidate state at commit `93107ee1d2f5c8aff7794a61892013659f2d79eb1935f3bf365c968eb34c698e`.

### Latest CI and candidate backend

- GitHub Actions run #566 ([49255823830](https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/49255823830)) passed on the exact candidate HEAD above.
- Backend: **307 passed, 1 deprecation warning**. Frontend tests, lint and production build passed.
- Candidate Render service `brief-lens-candidate-api` reports live on the same candidate SHA. Startup logs show Uvicorn listening on port 10000 and `GET /` returning HTTP 200. This is candidate backend deployment evidence, not a production API acceptance test.
- Render–Neon connectivity was checked by the project team and is treated as complete for BL-02. This statement does not substitute for the live saved-project user journey below.

### Project authorization audit

Source review covered `backend/app/routes/briefs.py`, `backend/app/services/project_store.py`, `backend/tests/test_brief_routes.py` and `backend/tests/test_project_store.py`.

- Project creation issues a random per-project bearer token; the database stores its SHA-256 hash, and comparisons use `hmac.compare_digest`.
- Retrieval, update, version listing, restore, reconciliation, PDF export and deletion are token-protected.
- Automated tests cover missing-token rejection, invalid-token reads/updates/history, token non-disclosure after creation, and cross-project isolation across read, update, history, restore, reconcile, export and delete.
- PostgreSQL-backed cross-project isolation coverage is also present in the backend test suite.
- The current implementation does **not** implement token expiry or revocation. Do not claim expired-token handling. A user who loses the browser-local project token may be unable to reopen the project through the current UI; this remains a product limitation rather than a tested expiry workflow.

### Remaining release boundaries

- The latest Vercel preview is behind the candidate HEAD. A new deployment attempt was blocked by the Vercel free daily deployment quota (HTTP 402); no quota upgrade was made.
- The agreed release method is Vercel CLI direct-to-Production using the exact approved commit after all P0 gates pass. No production Vercel alias, production Render service, production configuration or production environment variable has been changed.
- No complete live browser journey has yet been evidenced against a matching frontend/backend pair: create/save, fresh-session reopen, edit, client reply reconciliation, history/restore and latest-state PDF export.
- SCV3 execution invokes available deterministic detectors for all 38 inputs, but 26 remain diagnostic-unsupported and are excluded from quality scoring. Independent dual review is still pending; do not claim 38-case quality validation.
- BL-06 semantic quote and gap-field evaluator tooling is implemented, but reviewer annotations are still pending; semantic support and final gap coverage remain unmeasured.
- Manual keyboard, screen-reader, contrast, 200% zoom/reflow and mobile/touch checks remain outstanding. Source-level tests are not WCAG conformance evidence.
- Member-confirmed contribution statements, consented participant walkthrough and timed demo rehearsal remain outstanding.

**Release decision: NO-GO for production until the exact frontend/backend pair and all P0 acceptance gates are verified. PR #49 remains open, draft and unmerged.**
