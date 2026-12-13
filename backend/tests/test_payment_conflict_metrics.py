"""Separate labelled benchmark for explicit online-payment policy conflicts.

This fixture is intentionally separate from SCV2: payment-policy detection has
its own rule, labels, denominator, and report. It is a small regression benchmark,
not a claim of broad semantic accuracy.
"""
from app.rules.contradiction_detection import detect_payment_policy_conflict
from app.services.quality_metrics import evaluate_conflict_detection


LABELLED_PAYMENT_CASES_V1 = [
    {
        "id": "PAY01",
        "text": (
            "Build a website. Accept online payments. "
            "No online payments are required."
        ),
        "conflict": "Payment method",
    },
    {
        "id": "PAY02",
        "text": (
            "Build a website for a bookstore. "
            "The website must include online payment functionality so customers "
            "can pay for their orders. Online payment functionality must not be "
            "included in the website."
        ),
        "conflict": "Payment method",
    },
    {
        "id": "PAY03",
        "text": (
            "Build a website. Accept online payments so customers can pay online. "
            "The website must not include online payments."
        ),
        "conflict": "Payment method",
    },
    {
        "id": "PAY04",
        "text": "Build a website. Accept online payments.",
        "conflict": None,
    },
    {
        "id": "PAY05",
        "text": "Build a website. Online payments must not be included.",
        "conflict": None,
    },
    {
        "id": "PAY06",
        "text": "Build a website. Do not include online payments.",
        "conflict": None,
    },
    {
        "id": "PAY07",
        "text": "Build a website. The website must not include online payments.",
        "conflict": None,
    },
]


def test_labelled_payment_policy_conflict_set_v1():
    for case in LABELLED_PAYMENT_CASES_V1:
        detected = detect_payment_policy_conflict(case["text"])
        if case["conflict"] is None:
            assert detected is None, case["id"]
        else:
            assert detected is not None, case["id"]
            assert detected["field"] == case["conflict"], case["id"]
            assert detected["positive_quote"] in case["text"]
            assert detected["negative_quote"] in case["text"]


def test_payment_policy_benchmark_metrics_are_auditable():
    cases = []
    analyses = {}
    for case in LABELLED_PAYMENT_CASES_V1:
        detected = detect_payment_policy_conflict(case["text"])
        cases.append({
            "id": case["id"],
            "expected_conflicts": [case["conflict"]] if case["conflict"] else [],
        })
        analyses[case["id"]] = {
            "detected_conflicts": (
                [{"field": detected["field"]}] if detected else []
            )
        }

    report = evaluate_conflict_detection(
        cases,
        analyses,
        case_set_version="PAYV1",
        environment="Automated deterministic unit benchmark",
        build_sha="test-build-sha",
    )

    assert report["conflict_precision"] == {
        "numerator": 3, "denominator": 3, "rate_percent": 100.0
    }
    assert report["conflict_recall"] == {
        "numerator": 3, "denominator": 3, "rate_percent": 100.0
    }
    assert report["false_positives"] == []
    assert report["false_negatives"] == []
    assert report["analysis_failures"] == []
