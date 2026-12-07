# BriefLens issue and submission-evidence log

This log distinguishes confirmed implementation/evidence gaps from defects that still require reproduction. An unchecked item is not proof that the application is broken.

| ID | Priority | Item | Evidence / reproduction | Status | Next action |
|---|---|---|---|---|---|
| BL-001 | P1 | Quote-verification and gap-coverage percentages not calculated | T01–T10 were manually reviewed, but the item-level numerators and denominators required by [evaluation-set.md](evaluation-set.md) have not been compiled. | Open — evidence task | Annotate each Confirmed item and each applicable missing field; calculate and report numerator, denominator and sample size. |
| BL-002 | P1 | Fresh production end-to-end evidence incomplete | Existing deployment was previously reported READY/working, but a fresh clean-browser record of analysis, edit, copy, API response, CORS and console checks is not present in the repository. | Open — verification task | Run a fresh production smoke test when deployment access is available; save genuine screenshots and record build/URL/date. |
| BL-003 | P1 | Full accessibility verification not recorded | The interface has semantic labels and status text in inspected JSX, but keyboard-only, contrast, zoom and narrow-screen checks have not been recorded as completed. | Open — verification task | Perform and document keyboard, focus, zoom, contrast and responsive checks. |
| BL-004 | P1 | AI request timeout configuration | The Gemini client sets `HttpOptions(timeout=45000)` (45 seconds per provider request); focused tests reported 4 passed and the full backend suite reported 84 passed, 1 warning. | Implemented and locally tested | Revisit only if production latency/error evidence suggests the timeout needs adjustment. |
| BL-005 | P1 | Edited-field provenance is not comprehensive | The frontend supports field editing and has a special-case overview sync path; it does not maintain a general per-field source/evidence provenance state for every user edit. | Open — UX/data-integrity review | Ensure edited values are visibly distinguishable from model output and never presented as source-verified facts. |
| BL-006 | P2 | Browser-local storage disclosure | Drafts and saved projects are persisted in `localStorage`. README and architecture documentation now disclose this behaviour and shared-browser risk. | Addressed in docs | Confirm wording remains aligned if persistence behaviour changes. |
| BL-007 | P2 | Evaluation output preservation | The evaluation runner selects the next unused versioned filename; focused tests reported 2 passed. | Implemented and locally tested | Keep existing raw outputs; do not overwrite prior evaluation evidence. |
| BL-008 | P2 | Unused Anthropic SDK dependency | The inspected application imports Gemini, not Anthropic; repository code search returned no Anthropic references. The unused `anthropic` pin was removed from `backend/requirements.txt`; the full backend suite subsequently reported 84 passed, 1 warning. | Addressed and covered by full local suite | Reassess dependencies when provider integrations change. |

## Submission evidence still required

- [ ] Calculate quote-verification rate from item-level review.
- [ ] Calculate gap coverage from item-level expected/detected fields.
- [ ] Record fresh production end-to-end test evidence.
- [ ] Record keyboard, contrast, zoom and responsive checks.
- [x] Confirm Gemini timeout and transient/non-transient provider retry behaviour with local regression tests.
- [ ] Complete truthful team contribution statements from each member's actual work.
- [ ] Capture genuine screenshots or a short demo recording from the tested build.

Last reviewed: 7 December 2026. Update statuses only when the corresponding evidence exists.
