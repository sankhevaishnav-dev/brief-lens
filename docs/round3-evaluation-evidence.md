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

### Gap-coverage annotation status — recalculation required

A first-pass manual annotation was attempted, but code review exposed an applicability mismatch: the website checklist's `design_preferences` field was conditional on subjective style words, while the labelled expectations for broad website requests also treat design direction as unresolved. The provisional 47/50 (94%) figure is therefore withdrawn and must not be used as a measured result.

The gap detector has now been changed so design preferences are considered unresolved for website requests generally, rather than only when words such as “modern”, “simple”, or “premium” appear. Regression tests were updated for both specific and broad website requests, plus a non-website negative control. These source changes require a fresh evaluation run before gap coverage can be recalculated.

**Current gap coverage: not measured.** Re-run T01–T10 on the updated commit, inspect the actual field-level missing-field outputs, then independently confirm the applicable expected-gap denominator before reporting a percentage.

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
| Gap coverage | Known applicable missing fields detected / all known applicable missing fields | **Not measured** — prior 47/50 provisional figure withdrawn after applicability mismatch found; rerun required after detector fix. |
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

- The 12 December run summary is an execution record, not an overall accuracy score. The previous provisional gap-coverage figure was withdrawn after review found an applicability mismatch. Re-run and second-review the field-level labels before reporting a score.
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


## Repository artifact availability audit — 12 December 2026

A follow-up repository check at integration commit `abef00d9b7d54569b2dadab09ac5292abb2291b401b3b56b380c4e4fc45ab832` found that neither `round3-final-evaluation.json` nor `round3-final-evaluation-2.json` is present in the tracked file tree of `round3/neon-main-integration`. The tracked `backend/evaluation-results*.json` files inspected on that branch are older, individual 7 December case runs and are not substitutes for the 12 December ten-case run.

The repository's currently listed, unexpired GitHub Actions artifacts are three deterministic conflict-evaluation artifacts associated with the payment-conflict and appointment-cancellation benchmark PR runs. They are not the Gemini T01–T10 full-run JSON. Therefore the December 12 run statistics and case summaries above remain **team-supplied/reported evidence that is not reproducible from the current integration-branch checkout or its currently listed Actions artifacts**. This audit does not establish that the raw file is absent from a team member's local machine or separate submission folder.

Before submission, attach the exact two raw files (or at minimum the later run used for the case table) to the repository or submission evidence package, preserve them unchanged, and record the tested commit/environment metadata. If the team cannot locate them, relabel the figures above as reported but unavailable for independent inspection; do not regenerate a new run and present it as the original December 12 run.

The annotation table above is intentionally still pending for independent semantic quote adjudication, applicable-gap denominators, conflict labels for each T-case, browser editability, and final pass/partial/fail decisions. The narrative case observations and durations are summaries of the supplied run, not a completed gold-label annotation sheet.

## Latest candidate CI follow-up — 13 December 2026

After adding a real PDF-generation smoke test, the candidate PR workflow completed again. This run supersedes run #469 for the current code candidate.

| Field | Recorded value |
|---|---|
| Workflow | BriefLens CI, run #472 |
| Workflow run ID | `49149472081` |
| Run conclusion | Success |
| Pull request | #49, draft; base `round3/neon-main-integration` |
| Candidate head SHA | `469d2ba165fa4f560fa9572fe7bd55f17db6746cc5253028e8e24dc319593524` |
| CI merge/build SHA | `12ff6b065599325b42dab045b7a17261908505bcc8b62c913a3498f830f74f08` |
| Backend tests | 282 passed, 1 deprecation warning, 1.62 seconds |
| PDF smoke test | Added a real ReportLab build check for PDF header, EOF marker and non-trivial output size; included in the passing backend suite |
| Frontend | ESLint and Vite production build passed |
| Scope evaluation | 25 cases; precision 100%, recall 100%, 0 false positives, 0 false negatives |
| Payment evaluation | 7 cases; precision 100%, recall 100%, 0 false positives, 0 false negatives |
| SCV3 candidate | 38 parsed; 12 evaluated; 26 unsupported; precision 100%, recall 100%, F1 100% on evaluated subset |

Artifacts from run #472:

| Evaluation | Artifact ID | SHA-256 of ZIP |
|---|---:|---|
| Scope conflict | `16691212396` | `b8fbe40e425bb9ef846709d983e82d63f3471903b543fcec3fee884a33058d1e` |
| Payment conflict | `16690728671` | `2278f39b9d608c8f18261ba767f3030431d7f448e442c178fd4094c296cc9a61` |
| SCV3 candidate | `16691525722` | `de5146f6382997716fb662a00c4c5fbe33122f1dce460b85bfe0d58f04c3389c` |

**Interpretation:** these metrics are bounded deterministic test-set results. SCV3 remains a tuned diagnostic retest, not an unbiased holdout. Only 12 of 38 cases have enabled adapters; 26 unsupported cases are not passes. Candidate labels still require independent adjudication. The CI merge/build SHA is distinct from the candidate head SHA and both must be retained in citations.

## Candidate PR CI execution — 13 December 2026

A candidate review pull request (#49) ran the repository CI workflow against the pushed Round 3 candidate. The Actions workflow checks out the pull-request merge ref; therefore distinguish the candidate head SHA from the synthetic merge/build SHA recorded by the evaluators.

| Field | Recorded value |
|---|---|
| Workflow | BriefLens CI, run #469 |
| Workflow run ID | `49148972604` |
| Run conclusion | Success |
| Pull request | #49, draft; base `round3/neon-main-integration` |
| Candidate branch | `round3/100-point-candidate` |
| Candidate head SHA | `a71dfbfd092267b02139a874fec18c3edba600a3cf0216b6c7c7854bd76abd7d` |
| CI merge/build SHA | `c71f389af59b503df997a0852bec4931b4fb0cb604ff6b2eea9d2aece1206b36` |
| Backend tests | 281 passed, 1 deprecation warning, 1.83 seconds |
| Frontend | `npm ci`, ESLint and Vite production build passed |
| Scope evaluation | 25 cases; precision 100%, recall 100%, 0 false positives, 0 false negatives |
| Payment evaluation | 7 cases; precision 100%, recall 100%, 0 false positives, 0 false negatives |
| SCV3 candidate | 38 parsed; 12 evaluated; 26 unsupported; precision 100%, recall 100%, F1 100% on evaluated subset |

GitHub Actions uploaded three distinct artifacts for this run:

| Evaluation | Artifact ID | SHA-256 of ZIP |
|---|---:|---|
| Scope conflict | `16691196329` | `a234c0ff5fe8b07ceb1f72e374ea4d33be3f93b070db8bc2c8f78a25f160e6e3` |
| Payment conflict | `16691111387` | `be596e9aac5c4dfb030f7ee80a4d0790d7c2d8dd84c164ec0333c1e024b821cd` |
| SCV3 candidate | `16690673633` | `4c80e837859747ab4c1a4ad9139d032d5758b1dbb4eac1150b7983fb1ff44b60` |

**Interpretation and limits:** the 25-case scope and 7-case payment results are bounded deterministic test-set results, not broad semantic accuracy. SCV3 is a tuned diagnostic retest, not an unbiased holdout. Only 12 of 38 cases have enabled adapters; the 26 unsupported cases are not passes. Candidate labels have not yet been independently adjudicated. The SCV3 result therefore does not validate date conflicts, paired client-reply history, or other unsupported categories. The artifact build SHA is the PR merge ref, not the branch head; preserve both identities when citing these results.

A README-only evidence update was subsequently committed as candidate HEAD `72a37a98e80b4ef7f7055e6a8a6b97226ddc1d4a31e29d7ae338aed1d3d07db2`; its own PR CI run #470 was queued at the time this section was prepared. Do not attribute run #469 to that later docs commit.

## SCV3 candidate runner — CI execution on 13 December 2026

A separate 38-case SCV3 candidate specification and runner were added on branch `evaluation/scv3-labelled-benchmark`. The runner preserves SCV2 and PAYV1 as separate historical evaluation paths and explicitly separates supported case formulations from unsupported cases.

| Field | Recorded value |
|---|---|
| Workflow | BriefLens CI, run #394 |
| Workflow run ID | `49069874894` |
| Run conclusion | Success |
| Tested branch | `evaluation/scv3-labelled-benchmark` |
| Tested commit | `3ab6cd260b3f419a3f1fb2dd7f1c30c2f1b4214ce37a2cd21b159540fa87938f` |
| Backend job | Passed, including backend tests and SCV2, PAYV1 and SCV3 evidence generation |
| Frontend job | Passed, including lint and production build |
| SCV3 candidate cases | 38 |
| Explicitly evaluated cases | 10 |
| Unsupported cases | 28 |

GitHub Actions uploaded a distinct SCV3 evidence artifact:
`scv3-candidate-evaluation-85928a92148cb7e0e3eb7482d2ad911bd8a83ae7a146d0613a5781b1c7a5811a`
(artifact ID `16657541462`; created 2026-12-13 05:06:21 UTC; expires 2027-01-12).

The same workflow also uploaded separate SCV2 scope and PAYV1 payment evaluation artifacts. Their outputs must not be combined with SCV3.

**Interpretation:** this is evidence that the candidate runner executed successfully in CI and emitted a report. It is not evidence that all 38 cases are supported, that labels have been independently adjudicated, or that conflict detection has broad real-world accuracy. The 28 unsupported cases remain unsupported, not passes. The artifact must be downloaded and inspected before quoting its metric numerators or percentages. The candidate benchmark is still draft and its labels require adjudication before freeze.

The runner's supported subset is intentionally narrow. It currently measures only explicitly enabled formulations, while dates, paired client-reply history and other unvalidated formulations remain visible as unsupported. Gap coverage and semantic quote support are not measured by this SCV3 run.

Last updated: 13 December 2026.
