# BriefLens Round 3 — online-payment conflict evaluation

## Purpose and boundary

PAYV1 evaluates the deterministic online-payment policy rule in `backend/app/rules/contradiction_detection.py`. It is intentionally separate from SCV2 because payment-policy detection has its own rule, labels, and denominator. It does not measure AI semantic understanding, general language understanding, or other scope-conflict classes.

## Frozen labelled set

The source of truth is `backend/tests/test_payment_conflict_metrics.py`:

- PAY01–PAY03: three labelled positive cases containing opposing online-payment instructions.
- PAY04–PAY07: four negative controls covering a positive-only request and negative-only wording (including “do not include” and “must not include”).

The test asserts that each positive case returns the expected field and exact source clauses, and that each negative control returns no conflict.

## Metric definitions

The benchmark uses the shared field-level metric helper:

- Precision = TP / (TP + FP)
- Recall = TP / (TP + FN)

The expected passing assertion for this frozen fixture is 3 TP, 0 FP, and 0 FN: precision 3/3 = 100%; recall 3/3 = 100%. These are regression-test expectations, not a claim of broad real-world accuracy. Negative controls are listed separately; the conflict precision/recall denominator is based on predicted and expected positive conflict instances, not TN.

## Reproduction and raw evidence

From `backend/` run:

```powershell
py -m pytest -q tests/test_payment_conflict_metrics.py
py scripts/evaluate_payment_conflicts.py --environment local
```

The first command verifies the labelled cases and metric assertions. The second writes a timestamped, case-by-case JSON report to `payment-conflict-evaluation-results.json`; if that path already exists, the script creates a numbered filename instead of overwriting prior evidence. The report records the build SHA and per-case quoted evidence.

## Limitations and next validation

- Seven manually labelled examples are a small regression fixture, not a representative dataset.
- The detector covers explicit online-payment wording and does not establish robust handling of paraphrases, complex negation scope, multilingual requests, or other payment methods.
- Broader independent examples should be added with labels frozen before evaluation. Report results by conflict class and keep PAYV1 and SCV2 separate.
