# SCV3 candidate evaluation addendum — 13 December 2026

This record supplements `docs/round3-evaluation-evidence.md`. It does not change SCV2 and does not claim independent adjudication of the proposed SCV3 labels.

## Run identity

| Field | Recorded value |
|---|---|
| Workflow run ID | `49076847864` |
| Branch | `evaluation/scv3-labelled-benchmark` |
| Source commit | `e162d5d288c89650b459ac30593096e7e145c60622706a9a2ff0abc21e297d5c` |
| Evaluated build SHA in artifact | `82c39a9107bbb43ca02f5ed5525da6fe9f788aaa4364ebadd6ac2f687f811372` |
| CI conclusion | Success — backend tests, frontend lint/build, and scope/payment/SCV3 evidence generation completed |
| SCV3 candidate cases | 38 |
| Evaluated cases | 12 |
| Unsupported cases | 26 |

## Category coverage

| Category | Evaluated | Unsupported |
|---|---:|---:|
| Dates | 0/5 | 5 |
| Scope | 4/6 | 2 |
| Ordering/payment/delivery | 0/6 | 6 |
| Authentication/access | 0/4 | 4 |
| Integration/platform | 0/4 | 4 |
| Client reply vs prior requirement | 0/5 | 5 |
| Negative controls | 8/8 | 0 |

## Metrics on the evaluated subset only

| Measure | Result |
|---|---:|
| Field-level TP / FP / FN | 2 / 0 / 2 |
| Precision | 2/2 = 100% |
| Recall | 2/4 = 50% |
| F1 | 66.67% |
| Case-level TP / FP / FN / TN | 2 / 0 / 2 / 8 |
| Case-level false-positive rate | 0/8 = 0% |

True positives: S03 (table booking) and S04 (delivery). False negatives: S01 (online ordering) and S02 (authentication). No false positives were recorded in the eight evaluated negative controls. The case-level FPR denominator is only those eight evaluated negative cases; unsupported cases are not counted as negative passes.

## Limitations and next actions

- The runner labels this a **tuned diagnostic retest, not an unbiased holdout** because detector changes were informed by earlier SCV3 output.
- Candidate labels still require independent adjudication and must be frozen before an unbiased evaluation.
- The 26 unsupported cases remain unscored. No performance claim is made for their categories.
- This SCV3 runner measures conflict detections only. It does not measure gap coverage, literal quote presence, or semantic quote validity.
- The separate `evaluate_labelled_cases` helper reports quote substring presence and known-gap coverage only when supplied with a case-level annotation set. The existence of that helper and its unit tests is not a measured result for the current SCV3 run.
- BL-06 remains open: independently review quote-support and applicable-gap annotations, record every numerator and denominator, and keep literal substring presence separate from semantic entailment.

## Artifact

The inspected CI artifact is `scv3-candidate-evaluation-82c39a9107bbb43ca02f5ed5525da6fe9f788aaa4364ebadd6ac2f687f811372` (artifact ID `16660228610`).
