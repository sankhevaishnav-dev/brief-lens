# Round 3 evaluation evidence

## Purpose and evidence rules

This document separates measured results, manually observed feature checks, and metrics that have not yet been calculated. A successful API response or a passing test is not by itself an accuracy pass. Do not convert targets into achieved results.

## Evaluation run recorded on 12 December 2026

| Field | Recorded value |
|---|---|
| Run timestamp | 2026-12-12 06:26:45 UTC |
| Model | `gemini-3.8-flash` |
| Labelled cases submitted | 10 |
| Completed model analyses | 9 |
| Expected rejections | 1 |
| Runner errors | 0 |

The run summary above is recorded in the team's evaluation-run output. It establishes execution counts only. The full per-case expected-versus-actual annotations, source-quote item counts, applicable-gap counts, and measured durations are not reproduced here; therefore this run does **not** establish quote-verification rate, gap coverage, or a ten-case accuracy percentage.

## Round 2 commitments — Round 3 delivery evidence

The three scored improvements are the exact commitments in the Round 2 final submission:

1. **Reliable saved briefs in production.** Server-side save/reopen, client answers, and PDF export with persistent storage. The team reports that save, reopen, and PDF export work in the production application. Keep the claim scoped to those exercised journeys; do not infer multi-user accounts, cross-device discovery, or a formal backup/retention policy.
2. **Client-reply reconciliation and version history.** The team reports that client-reply reconciliation, readable change labels, version history, and restore work. The team also reports testing multiple distinct changes. These are feature-level manual checks, not a measured user-study result.
3. **Broader conflict detection with measured quality.** The repository contains deterministic conflict rules and regression tests for additional policy/scope cases. The 12 December run summary records execution counts, but the required measured quality results are still outstanding until each labelled conflict has an expected label and actual result, including false positives and missed conflicts.

## Accuracy metrics — not yet calculated

Use the formulas from `docs/evaluation-set.md`. Preserve the numerator, denominator, sample size, case IDs, commit/build, and any failures.

| Metric | Formula | Result |
|---|---|---|
| Quote verification rate | Confirmed items with valid exact source quotes / all Confirmed items | **Not measured** — item-level annotations and denominator not compiled |
| Gap coverage | Known applicable missing fields detected / all known applicable missing fields | **Not measured** — expected and detected field counts not compiled |
| Conflict detection quality | Report per conflict class: true positives, false positives, false negatives; calculate precision and recall where labels support it | **Not measured** — per-case conflict labels and counts required |
| Processing time | Per-case submission-to-report durations; report median and range | **Incomplete** — 12 December run summary does not provide per-case durations here |
| Editable output rate | Valid project-request runs with editable brief, checklist, and questions / valid project-request runs | **Not measured** — per-run feature checks required; exclude expected rejection |

Round 1's initial targets were 100% quote verification, at least 90% gap coverage, under one minute processing time, and 100% editable output. These remain targets unless the corresponding measured results are calculated.

## Required annotation table

Complete one row per case from the preserved raw evaluation output. Do not infer missing values.

| Case ID | Commit/build | Environment | Expected result | Actual result | Valid quotes / confirmed items | Detected applicable gaps / expected gaps | Conflict TP / FP / FN | Duration (s) | Brief/checklist/questions editable | Pass / partial / fail | Evidence |
|---|---|---|---|---|---:|---:|---|---:|---|---|---|
| T01 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |
| T02 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |
| T03 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |
| T04 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |
| T05 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |
| T06 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |
| T07 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |
| T08 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |
| T09 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |
| T10 | Pending | Pending | Expected rejection | Pending | N/A | N/A | N/A | Pending | N/A | Pending | Pending |

## Interpretation and limitations

- The 12 December run summary is an execution record, not an accuracy score.
- The earlier 7 December T01–T10 review in `docs/testing.md` is a separate historical run and must not be merged with the 12 December run.
- Quote presence does not prove semantic entailment.
- Pattern-based conflict and exclusion rules can miss paraphrases, context, and negation scope.
- Production feature checks reported by the team should be described as manual checks unless captured test artifacts are available.
- Do not claim a formal accessibility audit, broad user research, production Groq failover, or independently verified security certification without evidence.

## Evidence still to attach

- Preserved raw JSON output for the 12 December run, with per-case annotations.
- Exact tested branch/commit and deployed frontend/backend build identifiers.
- Field-level quote and gap annotation sheet with reproducible calculations.
- Conflict test matrix covering payment, ordering, delivery/pickup, table booking, scope inclusion/exclusion, and incompatible requirements.
- Screenshots or recordings of save/reopen/export and client-reply/version/restore flows.
- Any production API/network/console traces actually captured.

Last updated: 12 December 2026.
