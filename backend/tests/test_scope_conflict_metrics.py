"""Round 3 labelled scope-conflict benchmark and metric integration (SCV2)."""
from app.rules.contradiction_detection import detect_scope_conflicts
from app.services.quality_metrics import evaluate_conflict_detection

# Frozen labels from test_scope_conflicts.py V2, promoted to a metric-ready set.
CASES = [
    ("SC01", "We need online ordering. No online ordering is required.", ["Online ordering"]),
    ("SC02", "Delivery must be available. No delivery is required.", ["Delivery"]),
    ("SC03", "Include table booking. No table booking is needed.", ["Table booking"]),
    ("SC04", "Users must log in. No login is required.", ["Authentication"]),
    ("SC05", "Integrate with external systems. No integrations are required.", ["External integrations"]),
    ("SC06", "No delivery, but online ordering is required.", []),
    ("SC07", "No table booking, but online ordering is required.", []),
    ("SC08", "The bakery website needs online ordering and delivery.", []),
    ("SC09", "No delivery, but pickup is required.", []),
    ("SC10", "Delivery must be available. No delivery is required.", ["Delivery"]),
    ("SC11", "No pickup, but delivery is required.", []),
    ("SC12", "The app must support online orders. Online orders are not required.", ["Online ordering"]),
    ("SC13", "Shipping must be available. Shipping is not needed.", ["Delivery"]),
    ("SC14", "Include pickup. No pickup is required.", ["Pickup"]),
    ("SC15", "Provide table reservations. Table reservations are not needed.", ["Table booking"]),
    ("SC16", "Users should sign in. Sign-in is not required.", ["Authentication"]),
    ("SC17", "Integrate with external systems. No integrations are required.", ["External integrations"]),
    ("SC18", "No online ordering is required, but the site must provide delivery.", []),
    ("SC19", "The site must display delivery information. The client has not decided on delivery.", []),
    ("SC20", "Pickup is available, whereas delivery is excluded.", []),
    ("SC21", "The project needs a catalogue and contact form, with no account login.", []),
    ("SC22", "The website should explain integrations, but no external integrations are required.", []),
    ("SC23", "Customers can browse menu items and view opening hours.", []),
    ("SC24", "The system must allow users to cancel appointments. Do not allow users to cancel appointments.", ["Booking and cancellation rules"]),
    ("SC25", "No appointment cancellations are required.", []),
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
        "numerator": 12, "denominator": 12, "rate_percent": 100.0
    }
    assert report["false_positives"] == []
    assert report["false_negatives"] == []
    assert report["analysis_failures"] == []
    assert report["case_set_version"] == "SCV2"
    assert report["environment"] == "Automated deterministic unit benchmark"
