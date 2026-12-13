# BriefLens Round 3 — expanded scope-conflict evaluation (SCV2)

## Purpose and relationship to the historical report

This document records the expanded SCV2 fixture introduced after the original 23-case local run in `round3-conflict-evaluation.md`. The earlier report is retained unchanged as historical evidence; its timestamp, build SHA, and 23-case denominator must not be silently replaced with this expanded fixture.

SCV2 evaluates the deterministic non-payment scope-conflict detector. Payment-policy conflicts are measured separately by PAYV1.

## Frozen fixture and coverage

The single source of truth is `backend/tests/test_scope_conflicts.py`, constant `LABELLED_SCOPE_CASES_V2`.

- Total cases: 25 (SC01–SC25).
- Positive conflict cases: 13.
- Negative-control cases: 12.
- Positive classes represented: online ordering, delivery, pickup, table booking, authentication, external integrations, and appointment cancellation rules.
- SC24 adds opposing appointment-cancellation instructions.
- SC25 is a negative-only appointment-cancellation control.

The metric regression test imports this fixture directly, avoiding a second manually maintained list.

## Metric assertions

The automated test asserts:

| Measure | Count / rate |
|---|---:|
| True positives (TP) | 13 |
| False positives (FP) | 0 |
| False negatives (FN) | 0 |
| Precision | 13 / (13 + 0) = 100% |
| Recall | 13 / (13 + 0) = 100% |

Precision = TP / (TP + FP); recall = TP / (TP + FN). The test asserts no analysis failures. These figures describe the expected result on this small, fixed, manually labelled regression fixture only. The precision/recall metric does not use true negatives in its denominator; the 12 negative controls are still important for detecting false positives.

## Reproduction and raw report

From `backend/` run:

```powershell
py -m pytest -q tests/test_scope_conflicts.py tests/test_scope_conflict_metrics.py
py scripts/evaluate_conflicts.py --environment local
```

The first command verifies the fixture and metric assertions. The second writes a timestamped, case-by-case JSON report containing expected and detected fields, source quotes, metrics, environment, and build SHA. It does not overwrite an existing report; it chooses a numbered filename.

Do not describe the JSON report as freshly generated until the script has actually been run and its output retained with the submission evidence.

## Limitations

- This is a deterministic rule benchmark, not an evaluation of Gemini or AI semantic understanding.
- The fixture is small and manually labelled; some legacy cases are duplicated or near-duplicated.
- It does not establish robustness to broad paraphrase, multilingual input, long-distance context, or conflict classes not represented here.
- The appointment-cancellation examples test explicit cancellation language only.
- A passing CI run verifies the regression assertions; it does not establish production accuracy or deployment status.
