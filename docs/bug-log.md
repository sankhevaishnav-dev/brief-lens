> **Latest verification update — 9 December 2026:** The developer reported **178 backend tests passed, 1 warning** (Windows, Python 3.12), plus successful frontend lint and production build checks. See [testing.md](testing.md). These results are developer-reported local checks; they do not close the outstanding production evidence, measured accuracy, contribution verification or accessibility evidence tasks below. The 8 December production regression checks remain limited to the specific scenarios recorded in the testing log.

# BriefLens issue and submission-evidence log

This log distinguishes confirmed implementation/evidence gaps from defects that still require reproduction. An unchecked item is not proof that the application is broken.

| ID | Priority | Item | Evidence / reproduction | Status | Next action |
|---|---|---|---|---|---|
| BL-001 | P1 | Quote-verification and gap-coverage percentages not calculated | T01–T10 were manually reviewed, but the item-level numerators and denominators required by [evaluation-set.md](evaluation-set.md) have not been compiled. | Open — evidence task | Annotate each Confirmed item and each applicable missing field; calculate and report numerator, denominator and sample size. |
| BL-002 | P1 | Full production verification evidence incomplete | Developer-reported production checks include homepage loading, portfolio analysis, the 8 December mobile-app undecided-field regression, the T07-style subjective-design regression, and selected edit/copy workflows. Captured API request/response, CORS/network trace, console output and screenshots were not supplied. | Partially verified — selected manual workflows reported | Preserve the manual results as limited evidence; capture genuine browser network/console traces and screenshots only if available. Do not infer CORS correctness from a successful analysis alone. |
| BL-003 | P1 | Formal accessibility verification incomplete | Developer-reported local checks on 7 December 2026 covered keyboard navigation/focus, 200% zoom and a 390 × 844 viewport. No contrast measurements, screen-reader audit or formal WCAG audit were recorded. | Partially verified — manual checks reported | Record contrast checks and, if time permits, a screen-reader review. Do not claim WCAG conformance without an appropriate audit. |
| BL-004 | P1 | AI request timeout configuration | The Gemini client sets `HttpOptions(timeout=45000)` (45 seconds per provider request); focused timeout/retry tests were reported as 4 passed. Historical full-suite snapshots included 84 and 95 passing tests; the latest developer-reported complete suite on 8 December 2026 is 120 passed, 1 warning. | Implemented and locally tested | Revisit only if production latency/error evidence suggests the timeout needs adjustment. |
| BL-005 | P1 | Edited-field provenance is not comprehensive | The frontend has a special-case overview sync path that downgrades a related generated requirement to Unclear, clears its source quote and adds an edit reason. It does not maintain general per-field provenance for every editable brief field. | Open — UX/data-integrity review | Review all editable fields and make user edits distinguishable from model output; preserve the rule that edits are not source-verified facts. |
| BL-006 | P2 | Browser-local storage disclosure | Drafts and saved projects are persisted in `localStorage`. README and architecture documentation now disclose this behaviour and shared-browser risk. | Addressed in docs | Confirm wording remains aligned if persistence behaviour changes. |
| BL-007 | P2 | Evaluation output preservation | The evaluation runner selects the next unused versioned filename; focused tests reported 2 passed. | Implemented and locally tested | Keep existing raw outputs; do not overwrite prior evaluation evidence. |
| BL-010 | P1 | Subjective design wording leaked into deliverable description | Production request: “Create a premium, simple website for a bakery.” Both terms were classified Unclear with source quotes and reasons; the generated deliverable was “A website for a bakery” without repeating those subjective preferences. | Addressed for this regression — production retest PASS, 8 December 2026 | Keep the regression test; broaden coverage only if additional examples reveal missed wording. |
| BL-009 | P1 | Provider outage response and previous-report preservation | Retryable Gemini API errors previously surfaced as generic 502 responses; starting a new analysis also cleared the previous report before a successful response. A change now returns HTTP 503 with `Retry-After: 30` and a user-safe message, and retains the previous report if a new request fails. | Implemented; focused regression tests pending local run | Run `py -m pytest tests/test_brief_route_errors.py -v`, then verify a simulated provider outage in the UI. |
| BL-008 | P2 | Unused Anthropic SDK dependency | The inspected application imports Gemini, not Anthropic; repository code search returned no Anthropic references. The unused `anthropic` pin was removed from `backend/requirements.txt`; the earlier full backend suite reported 84 passed, 1 warning; the latest complete suite reported 95 passed, 1 warning. | Addressed and covered by full local suite | Reassess dependencies when provider integrations change. |

| BL-011 | P1 | Gemini server errors outside HTTP 503 did not reach fallback | Production analysis returned the safe HTTP 503 message while the provider logged a `ServerError`. Code review found the fallback gate only accepted status 503, even though transient retries already included 408, 500, 502 and 504. | Fix committed; local regression and production retest pending | Run the retry/fallback tests, then deploy and retest the live site. Confirm Groq credentials are configured in Render before expecting independent-provider failover. |\n\n## Submission evidence still required

- [ ] Calculate quote-verification rate from item-level review.
- [ ] Calculate gap coverage from item-level expected/detected fields.
- [x] Record a limited production homepage and AI-analysis smoke test (developer-reported; no network/console trace).
- [x] Record selected production edit/copy workflows (developer-reported, 8 December; no captured trace supplied).
- [ ] Complete captured API/CORS/network and console evidence.
- [x] Record local keyboard, zoom and narrow-viewport checks (developer-reported).
- [ ] Record contrast checks and any formal accessibility audit.
- [x] Confirm Gemini timeout and transient/non-transient provider retry behaviour with local regression tests.
- [ ] Complete truthful team contribution statements from each member's actual work.
- [ ] Capture genuine screenshots or a short demo recording from the tested build.

- [ ] Verify retryable provider-outage messaging and previous-report preservation after the latest changes.\n- [ ] Verify the expanded Gemini fallback gate (408/500/502/503/504) locally and in production; confirm Render Groq configuration.

Last reviewed: 8 December 2026. Update statuses only when the corresponding evidence exists.


| BL-012 | P1 | Provider token-per-minute exhaustion and truncated Groq fallback | Production logs show Gemini rate limiting, Groq TPM 429 responses, and Groq completions ending with `finish_reason=length`. The earlier fallback reused the full Gemini prompt and did not honour provider cooldowns. | Mitigation committed; production verification pending | Groq now receives a compact prompt containing the same source request and required response keys, retries one 429 after a bounded provider-directed cooldown, and uses the compact prompt for schema-correction retries. Confirm provider quota is sufficient; code cannot increase vendor account limits. |



> **Latest mobile regression verification — 9 December 2026:** Focused mobile-app regression tests: **4 passed**. Full backend suite: **178 passed, 1 warning**. The warning is a third-party OpenTelemetry deprecation warning from FastAPI telemetry. These are developer-reported local results; production retesting of the newest branch remains open.
