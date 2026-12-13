# BriefLens Round 3 — labelled conflict evaluation

## Purpose and boundary

This benchmark evaluates the deterministic scope-conflict rule in `backend/app/rules/contradiction_detection.py`. It is separate from the live Gemini end-to-end evaluation. A passing result demonstrates the rule against this labelled fixture; it does **not** establish production AI accuracy or general language understanding.

## Actual recorded run

| Field | Value |
|---|---|
| Raw source | `round3-conflict-evaluation-f601fb1.json` |
| Run timestamp | 2026-12-11 20:41:41.166213 UTC |
| Case-set version | SCV2 |
| Environment | local |
| Evaluated build SHA | `f601fb1ce61588980e298e4f8be85ddb9d9641afdd1229143796d778bd94213c` |
| Cases | 23 |
| Analysis failures | 0 |

## Measured results

| Measure | Count / rate |
|---|---:|
| Positive conflict instances | 12 |
| Negative-control cases | 11 |
| True positives (TP) | 12 |
| False positives (FP) | 0 |
| False negatives (FN) | 0 |
| True negatives (TN) | 11 |
| Precision | 12 / (12 + 0) = **100%** |
| Recall | 12 / (12 + 0) = **100%** |

Formulas: precision = TP / (TP + FP); recall = TP / (TP + FN). The 100% figures apply only to this fixed, labelled SCV2 set and this local run.

## Case-by-case results

| Case | Expected conflict | Detected conflict | Outcome |
|---|---|---|---|
| SC01 | Online ordering | Online ordering | TP |
| SC02 | Delivery | Delivery | TP |
| SC03 | Table booking | Table booking | TP |
| SC04 | Authentication | Authentication | TP |
| SC05 | External integrations | External integrations | TP |
| SC06 | None | None | TN |
| SC07 | None | None | TN |
| SC08 | None | None | TN |
| SC09 | None | None | TN |
| SC10 | Delivery | Delivery | TP |
| SC11 | None | None | TN |
| SC12 | Online ordering | Online ordering | TP |
| SC13 | Delivery | Delivery | TP |
| SC14 | Pickup | Pickup | TP |
| SC15 | Table booking | Table booking | TP |
| SC16 | Authentication | Authentication | TP |
| SC17 | External integrations | External integrations | TP |
| SC18 | None | None | TN |
| SC19 | None | None | TN |
| SC20 | None | None | TN |
| SC21 | None | None | TN |
| SC22 | None | None | TN |
| SC23 | None | None | TN |

## Coverage represented by the cases

The positive cases contain contradictory positive/negative statements about online ordering, delivery/shipping, table booking/reservations, authentication/sign-in, external integrations, and pickup. Negative controls include compatible combinations (such as pickup with delivery excluded), ordinary feature mentions, and distinctions between explaining a capability and implementing it.

## Reproduction

The repository fixture and metric integration are:
- `backend/tests/test_scope_conflicts.py` (SC01–SC23)
- `backend/tests/test_scope_conflict_metrics.py`

From `backend/`:

```powershell
py -m pytest -q tests/test_scope_conflicts.py tests/test_scope_conflict_metrics.py
```

The JSON run records the result above for build SHA `f601fb1ce61588980e298e4f8be85ddb9d9641afdd1229143796d778bd94213c`. The command above is the reproduction command; do not claim it was rerun on a later commit unless fresh test output is recorded.

## Limitations

- This is a deterministic scope-conflict detector evaluation only; it does not measure AI semantic understanding.
- The raw evaluation explicitly excludes payment-policy conflicts.
- It does not establish performance on paraphrases, long-distance context, complex negation scope, multilingual input, or conflict classes absent from SCV2.
- Some cases are duplicated or near-duplicated (for example SC02/SC10 and SC05/SC17), so 23 cases are not 23 wholly independent real-world scenarios.
- The run was local and tied to the build SHA above. It does not prove that this exact build is deployed in production.
- The test set is small and manually labelled. Broader independent validation is required before generalising the percentages.

## Recommended next validation

Add distinct, non-duplicated cases for payment policy, dates/deadlines, scope inclusion/exclusion, compound requirements, paraphrased negation, and multi-sentence context. Freeze expected labels before running the detector, then report TP/FP/FN per class and overall. Keep this extension separate from SCV2 so the original result remains reproducible.
