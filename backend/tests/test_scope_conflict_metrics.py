"""Round 3 labelled scope-conflict benchmark and metric integration (SCV2)."""
from app.rules.contradiction_detection import detect_scope_conflicts
from app.services.quality_metrics import evaluate_conflict_detection

# Reuse the labelled source fixture so the report and regression test
# cannot silently drift to different case sets.
from test_scope_conflicts import LABELLED_SCOPE_CASES_V2

CASES = [
    (case["id"], case["text"], [case["conflict"]] if case["conflict"] else [])
    for case in LABELLED_SCOPE_CASES_V2
]


def test_scope_conflict_v2_benchmark_metrics_are_auditable():
    cases = []
    analyses = {}
    for case_id, request_text, expected in CASES:
        cases.append({"id": case_id, "expected_conflicts": expected})
        analyses[case_id] = {
            "detected_conflicts": detect_scope_conflicts(request_text),
        }

    report = evaluate_conflict_detection(
        cases,
        analyses,
        case_set_version="SCV2",
        environment="Automated deterministic unit benchmark",
        build_sha="test-build-sha",
    )

    assert report["conflict_precision"] == {
        "numerator": 13, "denominator": 13, "rate_percent": 100.0
    }
    assert report["conflict_recall"] == {
        "numerator": 13, "denominator": 13, "rate_percent": 100.0
    }
    assert report["false_positives"] == []
    assert report["false_negatives"] == []
    assert report["analysis_failures"] == []
    assert report["case_set_version"] == "SCV2"
    assert report["environment"] == "Automated deterministic unit benchmark"
