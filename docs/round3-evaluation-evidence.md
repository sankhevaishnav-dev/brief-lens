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



## Raw evaluation files inspected on 12 December 2026

The following two full-run JSON files were supplied and inspected. They are separate runs of the same ten-case evaluation set; they are not the conflict-evaluation file.

| File | Run timestamp (UTC) | Model | Cases | Completed | Expected rejections | Runner errors |
|---|---|---|---:|---:|---:|---:|
| `round3-final-evaluation.json` | 2026-12-12 05:47:37.147894 | `gemini-3.8-flash` | 10 | 9 | 1 | 0 |
| `round3-final-evaluation-2.json` | 2026-12-12 06:26:45.509851 | `gemini-3.8-flash` | 10 | 9 | 1 | 0 |

### Measurable observations from the later run

Source: `round3-final-evaluation-2.json`.

| Measure | Observed value |
|---|---:|
| Completed analyses with case durations | 9 |
| Extracted requirement records | 25 |
| Records marked `quote_found` | 25 / 25 (100% recorded quote-presence status) |
| Missing-field records emitted | 51 |
| Mean per-case duration (completed analyses) | 8.885 seconds |
| Median per-case duration (completed analyses) | 8.747 seconds |
| Minimum / maximum per-case duration | 7.719 / 11.159 seconds |

Per-case durations (seconds): T01 9.221; T02 8.102; T03 8.459; T04 9.423; T05 7.719; T06 8.747; T07 8.152; T08 11.159; T09 8.985. T10 was an expected rejection and has a recorded duration of 0.0 seconds.

The 25/25 result is a count of records whose output field says `verification_status=quote_found`. It is **not independently adjudicated quote accuracy**: this JSON does not contain a human gold label for whether each extracted requirement is semantically supported by its source quote. Therefore do not report this as 100% quote accuracy.

The 51 missing-field records are output counts only. The raw run does not provide an independently annotated list of all applicable expected gaps, so gap coverage cannot be calculated from this count. The raw run also does not provide gold expected/actual conflict labels, so conflict precision/recall remain unmeasured.

### Earlier-run comparison

The 05:47:37 run contains 21 requirement records, all 21 marked `quote_found`, and 68 missing-field records. Its nine completed analyses have a mean duration of 9.394 seconds and median duration of 9.510 seconds (range 8.379–10.094 seconds). These are descriptive run observations only; differences between model outputs do not establish quality improvement without labelled expected-versus-actual adjudication.

### Required remaining evidence

- The separate `round3-conflict-evaluation-f601fb1.json` has **not** been supplied in the two uploaded files inspected here. Conflict-class metrics remain unmeasured.
- Expected-gap annotations and human quote-entailment labels are still needed to calculate gap coverage and independently verified quote accuracy.
- The raw files do not identify the exact source commit or deployed build for each run; record those separately before attributing results to a release.

## Accuracy metrics — not yet calculated

Use the formulas from `docs/evaluation-set.md`. Preserve the numerator, denominator, sample size, case IDs, commit/build, and any failures.

| Metric | Formula | Result |
|---|---|---|
| Quote verification rate | Confirmed items with valid exact source quotes / all Confirmed items | **Not independently measured** — later run has 25/25 records marked `quote_found`, but no human semantic-entailment labels |
| Gap coverage | Known applicable missing fields detected / all known applicable missing fields | **Not measured** — expected and detected field counts not compiled |
| Conflict detection quality | Report per conflict class: true positives, false positives, false negatives; calculate precision and recall where labels support it | **Not measured** — per-case conflict labels and counts required |
| Processing time | Per-case submission-to-report durations; report median and range | **Measured for the later raw run** — median 8.747 s; range 7.719–11.159 s (n=9) |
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
