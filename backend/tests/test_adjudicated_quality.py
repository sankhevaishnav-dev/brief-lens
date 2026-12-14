from scripts.evaluate_adjudicated_quality import evaluate_gaps, evaluate_quotes


def test_quote_metrics_use_semantic_adjudication_not_literal_presence():
    rows = [
        {"adjudication_status": "ADJUDICATED", "adjudicated_semantic_support": "yes", "literal_substring_present": "no"},
        {"adjudication_status": "ADJUDICATED", "adjudicated_semantic_support": "no", "literal_substring_present": "yes"},
        {"adjudication_status": "PENDING", "adjudicated_semantic_support": "", "literal_substring_present": "yes"},
    ]
    result = evaluate_quotes(rows)
    assert result["adjudicated_count"] == 2
    assert result["semantic_support_count"] == 1
    assert result["semantic_support_rate_percent"] == 50.0
    assert result["literal_substring_present_count"] == 1
    assert result["pending_or_unlabelled_count"] == 1


def test_gap_metrics_count_field_level_coverage_and_misses():
    rows = [
        {
            "adjudication_status": "ADJUDICATED",
            "case_id": "T01",
            "adjudicated_applicable_missing_fields": "budget;timeline;platform",
            "detected_missing_fields": "budget;timeline;extra",
        },
        {
            "adjudication_status": "PENDING",
            "case_id": "T02",
            "adjudicated_applicable_missing_fields": "design",
            "detected_missing_fields": "design",
        },
    ]
    result = evaluate_gaps(rows)
    assert result["adjudicated_case_count"] == 1
    assert result["applicable_field_count"] == 3
    assert result["detected_field_count"] == 3
    assert result["covered_field_count"] == 2
    assert result["missed_field_count"] == 1
    assert result["false_positive_field_count"] == 1
    assert result["field_precision_percent"] == 66.67
    assert result["field_recall_percent"] == 66.67
    assert result["pending_or_unlabelled_count"] == 1


def test_gap_micro_average_counts_repeated_fields_in_separate_cases():
    rows = [
        {"adjudication_status": "ADJUDICATED", "case_id": "T01",
         "adjudicated_applicable_missing_fields": "budget", "detected_missing_fields": "budget"},
        {"adjudication_status": "ADJUDICATED", "case_id": "T02",
         "adjudicated_applicable_missing_fields": "budget", "detected_missing_fields": ""},
    ]
    result = evaluate_gaps(rows)
    assert result["applicable_field_count"] == 2
    assert result["covered_field_count"] == 1
    assert result["field_recall_percent"] == 50.0


def test_blank_adjudication_produces_no_accuracy_claim():
    assert evaluate_quotes([{"adjudication_status": "PENDING"}])["semantic_support_rate_percent"] is None
    assert evaluate_gaps([{"adjudication_status": "PENDING"}])["field_recall_percent"] is None



def test_adjudicated_case_with_zero_expected_gaps_still_counts_false_positives():
    rows = [
        {
            "adjudication_status": "ADJUDICATED",
            "case_id": "T03",
            "adjudicated_applicable_missing_fields": "",
            "detected_missing_fields": "budget",
        },
        {
            "adjudication_status": "ADJUDICATED",
            "case_id": "T04",
            "adjudicated_applicable_missing_fields": "",
            "detected_missing_fields": "",
        },
    ]
    result = evaluate_gaps(rows)
    assert result["adjudicated_case_count"] == 2
    assert result["applicable_field_count"] == 0
    assert result["detected_field_count"] == 1
    assert result["false_positive_field_count"] == 1
    assert result["field_precision_percent"] == 0.0
    assert result["field_recall_percent"] is None
    assert result["pending_or_unlabelled_count"] == 0



def test_gap_precision_is_undefined_when_no_fields_were_predicted():
    rows = [
        {
            "adjudication_status": "ADJUDICATED",
            "case_id": "T05",
            "adjudicated_applicable_missing_fields": "",
            "detected_missing_fields": "",
        }
    ]
    result = evaluate_gaps(rows)
    assert result["adjudicated_case_count"] == 1
    assert result["field_precision_percent"] is None
    assert result["field_recall_percent"] is None
