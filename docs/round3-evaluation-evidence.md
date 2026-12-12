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

The run summary establishes execution counts. The raw JSON was also reviewed case by case against the expected observations in [the labelled evaluation set](evaluation-set.md). The observed output structure and quote-status counts are summarized below. This is a manual comparison of the supplied output, not an independent gold-labelled accuracy study; gap coverage and editable-output rate remain unmeasured.

## Round 2 commitments — Round 3 delivery evidence

The three scored improvements are the exact commitments in the Round 2 final submission:

1. **Reliable saved briefs in production.** Server-side save/reopen, client answers, and PDF export with persistent storage. The team reports that save, reopen, and PDF export work in the production application. Keep the claim scoped to those exercised journeys; do not infer multi-user accounts, cross-device discovery, or a formal backup/retention policy.
2. **Client-reply reconciliation and version history.** The team reports that client-reply reconciliation, readable change labels, version history, and restore work. The team also reports testing multiple distinct changes. These are feature-level manual checks, not a measured user-study result.
3. **Broader conflict detection with measured quality.** A deterministic scope-conflict test set (SCV2) was evaluated locally on 11 December 2026. Its measured precision and recall are both 100% on the 23 labelled cases described below. This is a bounded deterministic-rule result, not a measure of AI semantic understanding or payment-policy conflict detection.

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

The 51 missing-field records are output counts only. A separate conservative manual mapping against the written expected observations and website checklist yields a provisional 47/50 gap-coverage result; see the annotation and limitations below. This is not a gold-labelled benchmark because the original specification does not enumerate every applicable gap per case. The raw run also does not provide gold expected/actual conflict labels, so conflict precision/recall must be taken from the separate SCV2 deterministic conflict evaluation below, not inferred from this run.

### Case-by-case review of the later run

Counts below are taken directly from each completed case's JSON output. “Confirmed quote records” counts requirements whose status is Confirmed and whose verification_status is quote_found; it does not adjudicate whether the quote semantically supports the requirement. T10 was rejected before model analysis.

| Case | Expected behaviour checked against output | Requirements (confirmed / unclear) | Confirmed quote records | Missing-field records | Client questions | Duration (s) |
|---|---|---:|---:|---:|---:|---:|
| T01 | Five-page portfolio, gallery, contact form, launch date, and client-provided content extracted; budget and completion criteria remain unresolved. | 5 / 0 | 5 / 5 | 2 | 2 | 9.221 |
| T02 | “Modern” and “quickly” marked Unclear; major scope and timing gaps surfaced with linked questions. | 1 / 2 | 1 / 1 | 7 | 7 | 8.102 |
| T03 | Broad small-business website request retained without inventing pages, features, audience, budget, or deadline. | 1 / 0 | 1 / 1 | 6 | 6 | 8.459 |
| T04 | Bakery and online orders extracted; “modern” and “next month” marked Unclear; payment and delivery/pickup remain unresolved. | 2 / 2 | 2 / 2 | 8 | 8 | 9.423 |
| T05 | Explicit exclusion of online payment retained; no payment-provider question or payment requirement generated. | 2 / 0 | 2 / 2 | 6 | 6 | 7.719 |
| T06 | Five pages, blog, contact form, and “15 December” extracted; no year was added. | 4 / 0 | 4 / 4 | 3 | 3 | 8.747 |
| T07 | “Simple” and “premium” marked Unclear; design references/preferences requested. | 1 / 2 | 1 / 1 | 7 | 7 | 8.152 |
| T08 | Restaurant and table booking extracted; booking rules queried; no payment, delivery, or takeaway functionality assumed. | 2 / 0 | 2 / 2 | 6 | 6 | 11.159 |
| T09 | Only the broad business website request confirmed; major unspecified fields surfaced. | 1 / 0 | 1 / 1 | 6 | 6 | 8.985 |
| T10 | Unrelated greeting rejected by the project-term validation check; no model analysis output. | N/A | N/A | N/A | N/A | 0.000 |

Across T01–T09, the JSON contains 19 Confirmed requirement records and all 19 have verification_status=quote_found. There are also 6 Unclear requirement records, each marked quote_found, giving 25/25 quote-presence statuses overall. These are **recorded quote-presence counts**, not a human-verified semantic quote accuracy result. The table’s missing-field and question counts are output counts only; they do not establish whether every applicable gap was detected. The JSON contains brief, deliverable, and question data structures, but does not establish that those outputs were editable in the browser UI.

### Conservative manual gap-coverage annotation — later run

A manual annotation was made using the T01–T09 expected observations in `docs/evaluation-set.md` and the website checklist fields in `backend/app/checklists/website.json`. T10 is excluded because it is an expected rejection. The denominator includes only checklist gaps judged applicable to each case; booking, payment, and delivery/pickup fields are excluded unless the request makes that workflow relevant. The annotation is conservative but remains a human interpretation of broad expected-observation wording, not a pre-registered gold-label set.

| Case | Applicable expected gaps (manual labels) | Detected by output | Missed |
|---|---:|---:|---:|
| T01 | 3 | 2 | 1 — Design preferences |
| T02 | 7 | 7 | 0 |
| T03 | 6 | 6 | 0 |
| T04 | 4 | 4 | 0 |
| T05 | 6 | 6 | 0 |
| T06 | 4 | 3 | 1 — Design preferences |
| T07 | 7 | 7 | 0 |
| T08 | 6 | 6 | 0 |
| T09 | 7 | 6 | 1 — Design preferences |
| **Total** | **50** | **47** | **3** |

**Provisional manually annotated gap coverage: 47/50 = 94%.** The three missed fields are the website checklist's Design preferences field for T01, T06, and T09. This score is based on a retrospective manual mapping of the written expectations to checklist fields; because the original evaluation specification does not enumerate a complete per-case gold gap list, it should be presented as a provisional annotation result, not as an independently validated benchmark. A second reviewer should confirm the 50-field applicability labels before using this as a headline result.

### Earlier-run comparison

The 05:47:37 run contains 21 requirement records, all 21 marked `quote_found`, and 68 missing-field records. Its nine completed analyses have a mean duration of 9.394 seconds and median duration of 9.510 seconds (range 8.379–10.094 seconds). These are descriptive run observations only; differences between model outputs do not establish quality improvement without labelled expected-versus-actual adjudication.

## Deterministic scope-conflict evaluation — SCV2

The full case-by-case matrix, labels, reproduction command, and limitations are documented in [Round 3 deterministic conflict evaluation](round3-conflict-evaluation.md).

Source: `round3-conflict-evaluation-f601fb1.json`. Run timestamp: 2026-12-11 20:41:41.166213 UTC. Environment: local. Case-set version: SCV2. Evaluated build SHA: `f601fb1ce61588980e298e4f8be85ddb9d9641afdd1229143796d778bd94213c`.

| Measure | Result |
|---|---:|
| Labelled cases | 23 |
| Expected conflict instances | 12 |
| True positives (TP) | 12 |
| False positives (FP) | 0 |
| False negatives (FN) | 0 |
| True negatives (TN) | 11 |
| Conflict precision | 12 / (12 + 0) = **100%** |
| Conflict recall | 12 / (12 + 0) = **100%** |
| Analysis failures | 0 |

The labelled cases cover contradictory positive/negative requirements involving online ordering, delivery, table booking, authentication, external integrations, and pickup. They also include negative controls and unrelated requirements that should not be flagged. The 12 positive cases were SC01–SC05, SC10, SC12–SC17. The 11 negative cases were SC06–SC09, SC11, and SC18–SC23.

**Scope limitation:** the evaluation explicitly measures the deterministic scope-conflict detector only. It does not measure AI semantic understanding or payment-policy conflicts. It was run locally against the recorded build SHA, so it does not by itself establish that the same build is deployed in production or that production traffic has identical results. The 100% figures apply only to this 23-case labelled set.

## Accuracy metrics — status

| Metric | Formula | Result |
|---|---|---|
| Quote verification rate | Confirmed items with valid exact source quotes / all Confirmed items | **Not independently measured** — later run has 25/25 records marked `quote_found`, but no human semantic-entailment labels |
| Gap coverage | Known applicable missing fields detected / all known applicable missing fields | **Provisional manual annotation: 47/50 = 94%** across T01–T09; 3 misses (Design preferences in T01, T06, T09). Retrospective labels need second-review confirmation. |
| Deterministic scope-conflict precision | TP / (TP + FP) | **100% (12/12)** on local SCV2, 23 cases |
| Deterministic scope-conflict recall | TP / (TP + FN) | **100% (12/12)** on local SCV2, 23 cases |
| Processing time | Per-case submission-to-report durations; report median and range | **Measured for the later raw run** — median 8.747 s; range 7.719–11.159 s (n=9) |
| Editable output rate | Valid project-request runs with editable brief, checklist, and questions / valid project-request runs | **Not measured** — per-run feature checks required; exclude expected rejection |

Round 1's initial targets were 100% quote verification, at least 90% gap coverage, under one minute processing time, and 100% editable output. These remain targets unless the corresponding measured results are calculated. The measured SCV2 conflict results are a separate bounded metric and do not establish quote verification or gap coverage.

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

- The 12 December run summary is an execution record, not an overall accuracy score. The provisional gap-coverage figure is based on retrospective manual field applicability labels and should not be presented as an independently validated benchmark.
- The SCV2 conflict result is a local deterministic-rule benchmark on 23 labelled cases, not an AI semantic benchmark or production-wide guarantee.
- The earlier 7 December T01–T10 review in `docs/testing.md` is a separate historical run and must not be merged with the 12 December run.
- Quote presence does not prove semantic entailment.
- Pattern-based conflict and exclusion rules can miss paraphrases, context, and negation scope outside the tested cases.
- Production feature checks reported by the team should be described as manual checks unless captured test artifacts are available.
- Do not claim a formal accessibility audit, broad user research, production Groq failover, or independently verified security certification without evidence.

## Evidence still to attach

- Preserved raw JSON output for the 12 December run, with per-case annotations.
- Exact tested branch/commit and deployed frontend/backend build identifiers.
- Field-level quote and gap annotation sheet with reproducible calculations.
- Conflict test matrix covering payment, ordering, delivery/pickup, table booking, scope inclusion/exclusion, and incompatible requirements. SCV2 currently covers the stated deterministic categories but explicitly excludes payment-policy conflict evaluation.
- Screenshots or recordings of save/reopen/export and client-reply/version/restore flows.
- Any production API/network/console traces actually captured.

Last updated: 12 December 2026.
