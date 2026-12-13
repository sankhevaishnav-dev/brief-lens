# Round 3 completion guide

Last updated: 12 December 2026

This guide follows the official Round 3 rubric and the three commitments named in the Round 2 submission. It distinguishes work already reported complete from evidence that is still missing. Do not repeat a completed production journey just to create another screenshot; capture existing evidence if it is available.

## Current verified/reported position

| Area | Current position | Remaining action |
|---|---|---|
| Server-side save, reopen and PDF export | Team reports the production journeys work | Preserve screenshots or a short recording if available; do not re-test unless a defect is found |
| Client-reply reconciliation, readable change labels, version history and restore | Team reports these work, including multiple distinct changes | Preserve evidence; no repeat test required |
| 12 Dec labelled run | Team reports that raw JSON was recovered and T01–T10 reviewed case by case; 9 analyses completed, 1 expected rejection, 0 runner errors. **The raw JSON is not present in the current integration-branch file tree or the currently listed Actions artifacts.** | Locate and attach the original raw JSON from a team machine/submission folder, or disclose it as unavailable; do not substitute a new run |
| Quote verification | 19/19 Confirmed records have `quote_found`; 6/6 Unclear records also have quote-presence status | Human semantic-entailment adjudication is still required before reporting quote accuracy |
| Gap coverage | Not measured; design-preference detector fix committed and CI-verified | Re-run T01–T10 on updated commit and independently review applicable-gap denominator |
| Conflict quality | SCV2 local deterministic benchmark: 12 TP, 0 FP, 0 FN, 11 TN (100% precision/recall on 23 labelled cases) | Extend with distinct cases, especially payment policy; do not generalise beyond SCV2 |
| Processing time | Later run median 8.747 s; range 7.719–11.159 s across T01–T09 | Preserve raw run and environment/build metadata; T10 expected rejection excluded |
| Editable output rate | Not measured; JSON contains brief/deliverable/question structures | Verify actual browser editability for T01–T09; data presence alone is insufficient |
| Accessibility and user research | No formal audit/user study evidenced | Run a small, documented keyboard/mobile review; do not claim a formal audit |

## Step 1 — Freeze the submission baseline

1. Work on `round3/neon-main-integration`; do not edit production environment settings for documentation tasks.
2. Record the current commit SHA:
   ```powershell
   git branch --show-current
   git rev-parse HEAD
   git status --short
   ```
3. Record the production frontend and backend deployment identifiers from Vercel and Render. Do not copy secret environment-variable values into the report.
4. Keep the raw 12 December evaluation JSON unchanged. Make a separate annotation copy or spreadsheet.

**Done when:** branch, commit, deployment IDs, environment and model are recorded.

## Step 2 — Complete the 12 December evaluation record

The team-reported `round3-final-evaluation-2.json` run contains 10 cases: 9 completed analyses, 1 expected rejection and 0 runner errors. Its T01–T10 outputs were reported as compared with `docs/evaluation-set.md` and summarized case by case in `round3-evaluation-evidence.md`. A repository audit on 12 December found that the raw file is not present in the current integration-branch file tree or the currently listed Actions artifacts. This review is not a fully independent gold-label accuracy study.

1. The team reports that `round3-final-evaluation-2.json` was recovered and reviewed, but the original is not currently committed to the integration branch or available in the listed Actions artifacts. Locate it in the team's local/submission files and keep it unchanged. If it cannot be located, mark it unavailable; the reported figures cannot be independently reproduced from the current repository snapshot. The runner defaults to `evaluation-results.json` and uses a numbered filename if that file already exists.
2. From PowerShell:
   ```powershell
   cd backend
   Get-ChildItem evaluation-results*.json | Sort-Object LastWriteTime -Descending
   ```
3. Open the file and confirm it belongs to the 12 December run (timestamp/model/case count). Do not use a 7 December file as a substitute.
4. Case-level expected-versus-actual observations and durations are now recorded in `round3-evaluation-evidence.md`. Remaining annotations are expected/detected applicable gaps, human-adjudicated quote validity, conflict TP/FP/FN for these cases where applicable, browser editability, and final pass/partial/fail decisions.
5. Use the definitions in `docs/evaluation-set.md`. Exclude T10 from editable-output denominator because it is an expected rejection. Do not merge the separate 7 December subset.
6. If the raw file cannot be found, mark it unavailable. Do not rerun and call it the 12 December run.

**Formulas**
- Quote verification = valid exact quotes attached to Confirmed items / all Confirmed items.
- Gap coverage = applicable expected missing fields detected / all applicable expected missing fields.
- Conflict precision = TP / (TP + FP); recall = TP / (TP + FN). Report each conflict class separately; use N/A for zero denominator.
- Processing time = per-case submission-to-report duration; report median and range for T01–T09.
- Editable output = valid project-request runs with all three outputs editable/available / valid project-request runs.

**Partially complete:** raw run and case observations are recorded, and durations are measured. **Still open:** human-adjudicated quote validity, fresh evaluation and independently reviewed gap coverage, editable-output rate, and exact run build/environment metadata. Do not mark this step fully complete until those are supplied or explicitly declared unavailable.

## Step 3 — Finish the broader conflict test matrix

Use labelled test inputs and record expected and actual results. Include at least:
- Payment: online payment explicitly required vs explicitly excluded.
- Ordering: online ordering required vs not requested.
- Delivery/pickup: delivery only, pickup only, both, and neither specified.
- Table booking: booking explicitly requested; payment/delivery must not be inferred.
- Scope: a feature explicitly included vs explicitly excluded.
- Incompatible requirements: two mutually incompatible deadlines or scope statements.
- Negation and contrast: e.g. “include X, but do not include Y”.

For every case, record the exact input, expected conflict class, whether a conflict should be raised, actual result, TP/FP/FN, regression test name and commit. Include negative controls where no conflict should be raised. Never count a test as a true positive merely because the API returned 200.

**Done when:** the matrix contains both positive and negative examples, regression tests pass, and precision/recall are calculated per class.

## Step 4 — Reliability evidence

Latest GitHub Actions verification for commit `d85996df9b02bc0f6677165e0ac532c00a9568b40e65b7ec7968d1cca795e1ac`: backend job **passed**; frontend job **passed** (workflow runs frontend lint and production build). This verifies the repository CI workflow for that commit. It does not establish a fresh production deployment or measure semantic accuracy. [CI run #305](https://github.com/sankhevaishnav-dev/brief-lens/actions/runs/48946316334). Earlier developer-reported local checks: backend suite 220 passed, 1 skipped, 1 warning; frontend lint and build passed.

From the repository root:
```powershell
cd backend
py -m pytest
cd ..\frontend
npm.cmd run lint
npm.cmd run build
```

Save the complete terminal output with date, branch and commit. If a command fails, preserve the failure and fix it before recording a passing run.

Check the existing test suite covers empty/whitespace input, repeated requests, malformed model output, timeout/quota/provider errors, retry exhaustion, and safe rejection. Add tests only for uncovered cases; do not duplicate existing tests.

**CI verified:** backend and frontend jobs passed on commit `d85996d` (run #305). **Still open:** preserve detailed test output/warning annotations and exact tested commit in the submission evidence; CI success is not a production deployment or an accuracy benchmark.

## Step 5 — Usability and responsible-design review

These are remaining human-run checks; they cannot be truthfully marked complete from source code alone.

1. Open the production site at desktop and narrow mobile widths.
2. Complete one ordinary project analysis and inspect whether Confirmed, Unclear and Missing are understandable without coaching.
3. Use keyboard-only navigation: Tab/Shift+Tab, Enter/Space, visible focus, sensible reading order and no keyboard trap.
4. Check labels, contrast, error messages, loading states and whether destructive restore/delete actions are understandable.
5. Ask at least two intended users to complete the core task without coaching if time permits. Record participant count, task, observed friction and anonymised feedback. If not done, say no user study was conducted.
6. Keep privacy wording accurate: project access tokens are stored in browser localStorage; anyone with access to that browser profile may be able to use them. Do not use public/shared profiles for confidential briefs.

**Done when:** a dated checklist and real observations are saved. Do not call this a formal accessibility audit unless one was actually performed.

## Step 6 — Documentation and submission package

Update and cross-check:
- README: live frontend/backend URLs, setup, environment variable names, API routes, architecture, privacy, known limitations and links to current evidence.
- `docs/testing.md`: current dated test run at top; clearly label all older snapshots historical.
- `docs/round3-evaluation-evidence.md`: completed per-case table and measured metrics, or honest blockers.
- `docs/contributions.md`: each member must confirm their actual Round 3 contribution; the existing table is a role allocation from Round 1, not proof of Round 3 work.
- Final PDF/presentation: problem, users, workflow, actual stack/provider changes, three Round 2 commitments, test evidence, privacy/security/accessibility, limitations, roadmap, participant details and AI/tool/reused-material disclosures.

The official problem statement requires truthful contribution records and disclosure of significant AI tools, external services and reused material.

**Done when:** all links open, the live product and repository are correct, dates/build IDs agree, and every claim has evidence or is labelled as unverified/not measured.

## Current checklist status after 12 December evidence review


**Completed in repository documentation**
- [ ] Attach the original 12 December evaluation JSON; the team-reported review and case summaries exist, but the raw file is absent from the current integration branch/artifacts.\n- [x] GitHub Actions CI passed for backend and frontend on commit `d85996d` (run #305).
- [x] SCV2 deterministic conflict benchmark documented with its labelled case matrix and bounded precision/recall.
- [x] Later-run timing statistics recorded.

**Still open — do not mark complete yet**
- [ ] Human adjudication of whether each Confirmed source quote semantically supports its requirement.
- [x] Code review identified a design-preference applicability mismatch; detector and regression tests updated for all website requests.\n- [ ] Re-run T01–T10 on the updated commit and preserve raw JSON.\n- [ ] Independently annotate and second-review applicable gaps; gap coverage remains unmeasured.
- [ ] Browser-level verification that brief, checklist and questions are editable.
- [ ] Exact tested commit/build and environment metadata for the 12 December model run.
- [ ] Preserve terminal output for the latest backend tests, frontend lint and production build.
- [ ] Capture/attach evidence for the save/reopen/PDF and reconciliation/version/restore journeys.
- [ ] Complete keyboard/mobile usability review and record whether any intended-user study was conducted.
- [ ] Confirm individual contributions and submission/deadline compliance with the team/organiser.


### Repository artifact audit note

At integration commit `17a1395a7b2d9e1f7763dac35ed22ab36d088d2861d4708d5280608003ecba84`, the original 12 December Gemini full-run JSON remains absent from the integration branch and the currently listed Actions artifacts. Three listed Actions artifacts are deterministic conflict benchmark outputs, not the T01–T10 model run. This does not prove the file is absent from local team folders. The case summaries and timing figures are therefore treated as team-reported evidence until the original JSON is attached for independent inspection. See the repository-artifact audit in `round3-evaluation-evidence.md`.

## Step 7 — Final submission gate

- [ ] Live product opens.
- [ ] Repository is public/judge-accessible.
- [ ] Exact Round 2 commitments are each addressed with evidence.
- [ ] 12 December raw run is preserved and annotated, or its absence is disclosed.
- [ ] Quote, gap, conflict, duration and editable-output metrics use reproducible denominators.
- [ ] Backend tests and frontend lint/build outputs are saved.
- [ ] Save/reopen/PDF and reconciliation/version/restore evidence is retained (no repeat testing if existing evidence is sufficient).
- [ ] Privacy, security, accessibility, limitations and roadmap are accurate.
- [ ] Each participant confirms their own contribution.
- [ ] Build-window and submission-deadline compliance is checked with the organiser.

## What requires a team member

The assistant can update repository documentation and inspect source/configuration, but cannot honestly manufacture raw model outputs, screenshots of a person's live browser session, participant feedback, or individual contribution attestations. A team member must provide those artifacts or record that they were not collected.
