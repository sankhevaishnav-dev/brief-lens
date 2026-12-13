# Round 3 task guide — BriefLens

This guide distinguishes tasks already reported complete from the evidence work still required. Do not repeat completed product checks unless a new code change could have affected them.

## 1. Confirm the three Round 2 commitments

1. Reliable saved briefs in production: server-side save/reopen, client answers, persistent storage and PDF export.
2. Client-reply reconciliation and version history: apply client answers, show meaningful changes, browse versions and restore.
3. Broader conflict detection with measured quality: detect additional incompatible scope/policy statements and evaluate false positives and missed conflicts.

## 2. Record the completed product workflows

The team has reported successful production checks for save/reopen, PDF export, client-reply reconciliation, readable version-history labels, restore, and multiple distinct changes represented in history. Record these as team-reported manual checks. Do not call them independent automated tests, cross-device tests, multi-user access tests, or a formal user study unless separately performed.

## 3. Preserve the 12 December evaluation output

1. Open PowerShell in the repository's backend folder on the computer used for the evaluation.
2. Find the JSON file passed to the evaluation command's --output option. If no output path was specified, inspect the script's output location and preserve the generated JSON.
3. Copy the original JSON without editing it into a clearly named evidence folder, for example backend/evaluation-results/round3-2026-12-12.json.
4. Do not overwrite the original run. Keep a separate copy for any later retest.
5. Upload/share that JSON with the person compiling the evaluation.

The recorded run summary is 10 cases submitted, 9 completed analyses, 1 expected rejection and 0 runner errors. This does not identify the accuracy of the nine outputs.

## 4. Annotate T01–T10

Use docs/evaluation-set.md for the exact test inputs and expected checks. For each case:

1. Record the case ID and exact input.
2. Record the actual output from the preserved JSON.
3. For every Confirmed requirement, check whether its quote is present in the original request and whether the quote actually supports the requirement.
4. Count valid quoted Confirmed items and all Confirmed items.
5. List every applicable missing field expected from the test definition.
6. Mark which expected gaps the system actually detected.
7. For each conflict type, record expected conflict labels and actual detected conflicts.
8. Record measured duration if the raw output contains it. Do not estimate a missing duration.
9. Check whether the brief, checklist and questions are present and editable for valid requests. Exclude the expected rejection from this denominator.
10. Mark each case Pass, Partial or Fail and write a short reason.

For the expected-rejection case, record whether rejection was correct and why; do not count it as a valid successful analysis in the editable-output denominator.

## 5. Calculate the metrics

- Quote verification rate = valid source-supported quotes for Confirmed items / all Confirmed items × 100.
- Gap coverage = applicable expected gaps detected / all applicable expected gaps × 100.
- Conflict precision = true positives / (true positives + false positives) × 100.
- Conflict recall = true positives / (true positives + false negatives) × 100.
- Processing time = report median and range from per-case durations; state the number of valid durations.
- Editable output rate = valid analysis runs with editable brief, checklist and questions / valid analysis runs × 100.

Define each conflict class and expected label before reviewing actual results. Count a false positive when the system flags a conflict not in the labelled expected set; count a false negative when an expected conflict is missed. If a denominator is zero, report N/A rather than 0%.

## 6. Complete the conflict test matrix

Use at least one positive and one negative/control example for each relevant class: online payment enabled versus prohibited; online ordering enabled versus excluded; delivery versus pickup-only or delivery excluded; table booking enabled versus excluded; included feature versus explicitly out of scope; and two incompatible requirements for the same feature.

For every test, record input, expected conflict, actual detection, false-positive/false-negative outcome and commit tested. Include paraphrased wording, not only exact phrases, so pattern-based rules are not evaluated solely on the wording they were written to match.

## 7. Confirm deployed code versions

1. Open the Vercel project brief-lens and record the production frontend deployment commit.
2. Open the Render service brief-lens-api-625x and record the live backend deployment commit.
3. Record branch, commit SHA, deployment status and date/time in the evidence document.
4. Confirm the frontend API base URL points to https://brief-lens-api-625x.onrender.com.
5. Never paste API keys or the full database connection string into screenshots, chat or documentation.

A healthy /health response proves the health endpoint responds; it does not prove AI analysis, database persistence or all user journeys work.

## 8. Capture submission evidence

For each completed workflow, capture a screenshot or short screen recording showing: saved project reopened; exported PDF containing latest edits/client reply; client reply changing the relevant open gap; version history showing meaningful change descriptions; and restore returning the project to the selected earlier state.

Retain the original raw JSON, completed case annotation sheet, metric calculations and denominators, conflict test matrix, frontend/backend commit identifiers, and screenshots/traces if actually captured. Remove client secrets and personal data. Do not fabricate evidence.

## 9. Final submission review

- README production backend URL matches the active Round 3 service.
- Round 3 evidence page separates completed manual checks from measured metrics.
- Historical test counts are labelled with their dates.
- Contribution page reflects actual work completed by each member, confirmed by that member.
- All three Round 2 commitments have evidence and limitations.
- Targets are not described as achieved results unless measured.
- AI providers, hosting, frameworks, libraries and material AI assistance are disclosed as required by the hackathon rules.

## Current known blockers

- The 12 December raw per-case JSON and item-level annotations are needed to calculate accuracy metrics.
- Actual per-case durations are needed for median/range processing time.
- Each team member must confirm their own Round 3 contribution before the contribution record can be updated accurately.
- Production deployment identifiers should be refreshed immediately before final submission.