"""Formula tests for the labelled Round 3 quality report (fixture version QV1)."""
from app.services.quality_metrics import evaluate_labelled_cases, evaluate_conflict_detection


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
                {
                    "text": "5-page bakery website", "status": "Confirmed",
                    "source_quote": "5-page bakery website", "verification_status": "quote_found",
                },
                {
                    "text": "Online orders", "status": "Unclear",
                    "source_quote": "online orders", "verification_status": "quote_not_found",
                    "reason": "The source quote could not be verified against the original request.",
                },
            ],
            "missing_fields": [{"field": "Budget"}],
        },
        "QV02": {
            "requirements": [
                {
                    "text": "Portfolio website", "status": "Confirmed",
                    "source_quote": "portfolio website", "verification_status": "quote_found",
                },
            ],
            "missing_fields": [
                {"field": "Page count"},
                {"field": "Budget"},
                {"field": "Payment method"},
            ],
        },
    }

    report = evaluate_labelled_cases(
        LABELLED_CASES_QV1, analyses,
        case_set_version="QV1", environment="CI fixture", build_sha="test-build-sha",
    )

    assert report["quote_validity"] == {"numerator": 2, "denominator": 3, "rate_percent": 66.67}
    assert report["gap_coverage"] == {"numerator": 3, "denominator": 4, "rate_percent": 75.0}
    assert report["invalid_quotes"] == [
        {"case_id": "QV01", "requirement": "Online orders", "source_quote": "online orders"}
    ]
    assert report["false_positives"] == [{"case_id": "QV02", "field": "payment"}]
    assert report["misses"] == [{"case_id": "QV01", "field": "deadline"}]
    assert report["analysis_failures"] == []
    assert report["case_set_version"] == "QV1"
    assert report["environment"] == "CI fixture"
    assert report["build_sha"] == "test-build-sha"


def test_quality_metrics_reports_missing_analysis_as_failure_and_gap_misses():
    report = evaluate_labelled_cases(
        [LABELLED_CASES_QV1[0]], {},
        case_set_version="QV1", environment="CI fixture", build_sha="test-build-sha",
    )
    assert report["analysis_failures"] == ["QV01"]
    assert report["quote_validity"]["denominator"] == 0
    assert report["quote_validity"]["rate_percent"] is None
    assert report["gap_coverage"] == {"numerator": 0, "denominator": 2, "rate_percent": 0.0}
    assert report["misses"] == [
        {"case_id": "QV01", "field": "budget"},
        {"case_id": "QV01", "field": "deadline"},
    ]


def test_conflict_metrics_report_precision_recall_and_failure_cases():
    cases = [
        {"id": "C01", "expected_conflicts": ["Online ordering"]},
        {"id": "C02", "expected_conflicts": ["Delivery"]},
        {"id": "C03", "expected_conflicts": []},
    ]
    analyses = {
        "C01": {"detected_conflicts": [{"field": "Online ordering"}]},
        "C02": {"detected_conflicts": [{"field": "Pickup"}]},
        "C03": {"detected_conflicts": [{"field": "Authentication"}]},
    }
    report = evaluate_conflict_detection(
        cases, analyses,
        case_set_version="SCV1", environment="CI fixture", build_sha="test-build-sha",
    )
    assert report["conflict_precision"] == {"numerator": 1, "denominator": 3, "rate_percent": 33.33}
    assert report["conflict_recall"] == {"numerator": 1, "denominator": 2, "rate_percent": 50.0}
    assert report["false_positives"] == [
        {"case_id": "C02", "field": "pickup"},
        {"case_id": "C03", "field": "authentication"},
    ]
    assert report["false_negatives"] == [{"case_id": "C02", "field": "delivery"}]
    assert report["analysis_failures"] == []
    assert report["conflict_f1"] == {
        "numerator": 2, "denominator": 5, "rate_percent": 40.0
    }
    assert report["case_level_confusion_matrix"]["false_positive_rate"] == {
        "numerator": 1, "denominator": 1, "rate_percent": 100.0
    }


def test_conflict_metrics_count_missing_analysis_as_missed_conflict():
    report = evaluate_conflict_detection(
        [{"id": "C01", "expected_conflicts": ["Delivery"]}], {},
        case_set_version="SCV1", environment="CI fixture", build_sha="test-build-sha",
    )
    assert report["analysis_failures"] == ["C01"]
    assert report["conflict_precision"]["rate_percent"] is None
    assert report["conflict_recall"] == {"numerator": 0, "denominator": 1, "rate_percent": 0.0}
    assert report["false_negatives"] == [{"case_id": "C01", "field": "delivery"}]



def test_quote_metric_counts_verifier_downgraded_invalid_claims():
    case = {
        "id": "QV03",
        "original_request": "Build a portfolio website.",
        "known_missing_fields": [],
    }
    analyses = {
        "QV03": {
            "requirements": [
                {
                    "text": "Portfolio website",
                    "status": "Confirmed",
                    "source_quote": "portfolio website",
                    "verification_status": "quote_found",
                },
                {
                    "text": "Online payments",
                    "status": "Unclear",
                    "source_quote": "online payments",
                    "verification_status": "quote_not_found",
                    "reason": (
                        "The source quote could not be verified "
                        "against the original request."
                    ),
                },
                {
                    "text": "Modern design",
                    "status": "Unclear",
                    "source_quote": "",
                    "verification_status": "quote_not_found",
                    "reason": "The requirement is subjective and needs clarification.",
                },
            ],
            "missing_fields": [],
        },
    }

    report = evaluate_labelled_cases(
        [case], analyses,
        case_set_version="QV1", environment="CI fixture", build_sha="test-build-sha",
    )

    assert report["quote_validity"] == {
        "numerator": 1, "denominator": 2, "rate_percent": 50.0
    }
    assert report["invalid_quotes"] == [
        {
            "case_id": "QV03",
            "requirement": "Online payments",
            "source_quote": "online payments",
        }
    ]



def test_missing_negative_analysis_is_unscored_not_a_true_negative():
    report = evaluate_conflict_detection(
        [{"id": "C01", "expected_conflicts": []}], {},
        case_set_version="SCV1", environment="CI fixture", build_sha="test-build-sha",
    )
    confusion = report["case_level_confusion_matrix"]
    assert confusion["true_negatives"] == 0
    assert confusion["false_positive_rate"] == {
        "numerator": 0, "denominator": 0, "rate_percent": None
    }
    assert confusion["unscored_cases"] == ["C01"]
