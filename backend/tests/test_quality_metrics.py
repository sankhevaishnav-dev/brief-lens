"""Formula tests for the labelled Round 3 quality report (fixture version QV1)."""
from app.services.quality_metrics import evaluate_labelled_cases


LABELLED_CASES_QV1 = [
    {
        "id": "QV01",
        "original_request": "Need a 5-page bakery website with a contact form.",
        "known_missing_fields": ["Budget", "Deadline"],
    },
    {
        "id": "QV02",
        "original_request": "Build a portfolio website with a contact form.",
        "known_missing_fields": ["Page count", "Budget"],
    },
]


def test_quality_metrics_report_numerators_denominators_and_failures():
    analyses = {
        "QV01": {
            "requirements": [
                {"text": "5-page bakery website", "status": "Confirmed", "source_quote": "5-page bakery website"},
                {"text": "Online orders", "status": "Confirmed", "source_quote": "online orders"},
            ],
            "missing_fields": [{"field": "Budget"}],
        },
        "QV02": {
            "requirements": [
                {"text": "Portfolio website", "status": "Confirmed", "source_quote": "portfolio website"},
            ],
            "missing_fields": [
                {"field": "Page count"},
                {"field": "Budget"},
                {"field": "Payment method"},
            ],
        },
    }

    report = evaluate_labelled_cases(
        LABELLED_CASES_QV1,
        analyses,
        case_set_version="QV1",
        environment="CI fixture",
        build_sha="test-build-sha",
    )

    assert report["quote_validity"] == {
        "numerator": 2,
        "denominator": 3,
        "rate_percent": 66.67,
    }
    assert report["gap_coverage"] == {
        "numerator": 3,
        "denominator": 4,
        "rate_percent": 75.0,
    }
    assert report["invalid_quotes"] == [
        {"case_id": "QV01", "requirement": "Online orders", "source_quote": "online orders"}
    ]
    assert report["false_positives"] == [
        {"case_id": "QV02", "field": "payment"}
    ]
    assert report["misses"] == [
        {"case_id": "QV01", "field": "deadline"}
    ]
    assert report["analysis_failures"] == []
    assert report["case_set_version"] == "QV1"
    assert report["environment"] == "CI fixture"
    assert report["build_sha"] == "test-build-sha"


def test_quality_metrics_reports_missing_analysis_as_failure_and_gap_misses():
    report = evaluate_labelled_cases(
        [LABELLED_CASES_QV1[0]],
        {},
        case_set_version="QV1",
        environment="CI fixture",
        build_sha="test-build-sha",
    )
    assert report["analysis_failures"] == ["QV01"]
    assert report["quote_validity"]["denominator"] == 0
    assert report["quote_validity"]["rate_percent"] is None
    assert report["gap_coverage"] == {
        "numerator": 0,
        "denominator": 2,
        "rate_percent": 0.0,
    }
    assert report["misses"] == [
        {"case_id": "QV01", "field": "budget"},
        {"case_id": "QV01", "field": "deadline"},
    ]
