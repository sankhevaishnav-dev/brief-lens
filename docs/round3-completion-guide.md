# Round 3 completion guide

Last updated: 12 December 2026

This guide follows the official Round 3 rubric and the three commitments named in the Round 2 submission. It distinguishes work already reported complete from evidence that is still missing. Do not repeat a completed production journey just to create another screenshot; capture existing evidence if it is available.

## Current verified/reported position

| Area | Current position | Remaining action |
|---|---|---|
| Server-side save, reopen and PDF export | Team reports the production journeys work | Preserve screenshots or a short recording if available; do not re-test unless a defect is found |
| Client-reply reconciliation, readable change labels, version history and restore | Team reports these work, including multiple distinct changes | Preserve evidence; no repeat test required |
| 12 Dec labelled run | 10 submitted; 9 analyses completed; 1 expected rejection; 0 runner errors | Recover raw JSON and annotate each case; execution counts are not accuracy |
| Quote verification | Not measured for the 12 Dec run | Count valid exact quotes and all Confirmed items |
| Gap coverage | Not measured | Count expected applicable missing fields and those detected |
| Conflict quality | Not measured | Label conflicts and calculate TP, FP, FN by class |
| Processing time | Per-case values not in the summary | Extract durations from raw JSON |
| Editable output rate | Not measured | Check brief, checklist and questions on each valid project request |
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

The recorded run summary is 10 cases submitted, 9 completed analyses, 1 expected rejection and 0 runner errors. That is an execution summary only.

1. Locate the preserved raw output in the backend directory. The runner defaults to `evaluation-results.json` and uses a numbered filename if that file already exists.
2. From PowerShell:
   ```powershell
   cd backend
   Get-ChildItem evaluation-results*.json | Sort-Object LastWriteTime -Descending
   ```
3. Open the file and confirm it belongs to the 12 December run (timestamp/model/case count). Do not use a 7 December file as a substitute.
4. For each T01–T10, complete the annotation table in `round3-evaluation-evidence.md`: expected vs actual result, quote counts, expected/detected applicable gaps, conflict TP/FP/FN, duration, editable outputs, pass/partial/fail and evidence.
5. Use the definitions in `docs/evaluation-set.md`. Exclude T10 from editable-output denominator because it is an expected rejection. Do not merge the separate 7 December subset.
6. If the raw file cannot be found, mark it unavailable. Do not rerun and call it the 12 December run.

**Formulas**
- Quote verification = valid exact quotes attached to Confirmed items / all Confirmed items.
- Gap coverage = applicable expected missing fields detected / all applicable expected missing fields.
- Conflict precision = TP / (TP + FP); recall = TP / (TP + FN). Report each conflict class separately; use N/A for zero denominator.
- Processing time = per-case submission-to-report duration; report median and range for T01–T09.
- Editable output = valid project-request runs with all three outputs editable/available / valid project-request runs.

**Done when:** each metric has numerator, denominator, sample size, case IDs and build SHA, or is explicitly marked unavailable.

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

The team previously reported a backend suite of 149 passed and 1 warning, plus frontend lint/build success. Treat these as developer-reported local results, not independent production assurance.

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

**Done when:** fresh test outputs, warning details, durations and commit are recorded.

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
