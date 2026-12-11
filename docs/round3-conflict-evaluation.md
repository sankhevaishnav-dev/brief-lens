# BriefLens Round 3 — labelled conflict evaluation

## Purpose and boundary

This benchmark evaluates the deterministic scope-conflict rule in
`backend/app/rules/contradiction_detection.py`. It is separate from the live
Gemini end-to-end evaluation. A passing result demonstrates the rule against
this labelled fixture; it does **not** establish production AI accuracy or
general language understanding.

## Frozen case set

- Version: **SCV2**
- Source cases: SC01–SC23 in `backend/tests/test_scope_conflicts.py`
- Metric integration: `backend/tests/test_scope_conflict_metrics.py`
- Positive labels: 12 field-level include/exclude conflicts.
- Negative labels: 11 cases with no same-field contradiction, including
  cross-feature negation and ordinary feature mentions.

The test runner invokes the deterministic detector directly, then passes
expected and detected field labels to
`evaluate_conflict_detection`. This preserves field-level true positives,
false positives and false negatives and reports precision/recall numerator
and denominator.

## Run

From `backend/`:

```powershell
py -m pytest -q tests/test_scope_conflicts.py tests/test_scope_conflict_metrics.py
```

## Interpretation

The fixture test asserts 12/12 precision and 12/12 recall for SCV2. These are
**unit-benchmark expectations**, not a claim that a fresh run has passed until
the command is executed on the target commit. They are not a production or
Gemini accuracy score.

For the final report, record:
- exact commit/build SHA and test command;
- pass/fail output and test environment;
- any changed labels or detector behaviour as a new case-set version;
- separate live end-to-end results, with failures and false positives.

Do not merge this fixture score with quote validity or gap coverage. Those
metrics use their own labelled cases and denominators.
