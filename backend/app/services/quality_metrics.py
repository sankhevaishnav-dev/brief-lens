"""Deterministic quality metrics for labelled BriefLens analysis snapshots."""
from app.rules.question_generation import canonical_gap


def _conflict_key(value: str) -> str:
    """Normalize conflict labels without collapsing distinct scope fields."""
    return " ".join(str(value).strip().casefold().replace("_", " ").split())


def evaluate_labelled_cases(
    cases: list[dict],
    analyses: dict[str, dict],
    *,
    case_set_version: str,
    environment: str,
    build_sha: str,
) -> dict:
    """Calculate quote validity and known-gap coverage with auditable denominators."""
    valid_quotes = 0
    quote_checks = 0
    covered_gaps = 0
    known_gaps_total = 0
    false_positives = []
    misses = []
    invalid_quotes = []
    analysis_failures = []

    for case in cases:
        case_id = str(case["id"])
        analysis = analyses.get(case_id)
        known = {
            canonical_gap(item)
            for item in case.get("known_missing_fields", [])
            if canonical_gap(item)
        }
        known_gaps_total += len(known)

        if not isinstance(analysis, dict):
            analysis_failures.append(case_id)
            misses.extend({"case_id": case_id, "field": field} for field in sorted(known))
            continue

        request_text = str(case.get("original_request", ""))
        requirements = analysis.get("requirements", [])
        for item in requirements if isinstance(requirements, list) else []:
            if not isinstance(item, dict):
                continue
            # Include Confirmed claims and claims downgraded by the literal
            # quote verifier; otherwise invalid quotes vanish from the metric.
            verifier_downgrade = (
                item.get("verification_status") == "quote_not_found"
                and item.get("reason") == (
                    "The source quote could not be verified "
                    "against the original request."
                )
            )
            if item.get("status") != "Confirmed" and not verifier_downgrade:
                continue
            quote_checks += 1
            quote = item.get("source_quote")
            if isinstance(quote, str) and quote and quote in request_text:
                valid_quotes += 1
            else:
                invalid_quotes.append({
                    "case_id": case_id,
                    "requirement": item.get("text", ""),
                    "source_quote": quote or "",
                })

        detected = {
            canonical_gap(item.get("field", ""))
            for item in analysis.get("missing_fields", [])
            if isinstance(item, dict) and canonical_gap(item.get("field", ""))
        }
        covered = known & detected
        covered_gaps += len(covered)
        false_positives.extend({"case_id": case_id, "field": field} for field in sorted(detected - known))
        misses.extend({"case_id": case_id, "field": field} for field in sorted(known - detected))

    return {
        "case_set_version": case_set_version,
        "environment": environment,
        "build_sha": build_sha,
        "quote_validity": {
            "numerator": valid_quotes,
            "denominator": quote_checks,
            "rate_percent": round(valid_quotes / quote_checks * 100, 2) if quote_checks else None,
        },
        "gap_coverage": {
            "numerator": covered_gaps,
            "denominator": known_gaps_total,
            "rate_percent": round(covered_gaps / known_gaps_total * 100, 2) if known_gaps_total else None,
        },
        "invalid_quotes": invalid_quotes,
        "false_positives": false_positives,
        "misses": misses,
        "analysis_failures": analysis_failures,
    }


def evaluate_conflict_detection(
    cases: list[dict],
    analyses: dict[str, dict],
    *,
    case_set_version: str,
    environment: str,
    build_sha: str,
) -> dict:
    """Measure field-level conflict precision/recall on labelled cases.

    Each case requires id and expected_conflicts (field labels). Each analysis
    supplies detected_conflicts as objects with a field key. Missing analyses
    count as missed expected conflicts, never as successful empty predictions.
    """
    true_positives = []
    false_positives = []
    false_negatives = []
    analysis_failures = []

    for case in cases:
        case_id = str(case["id"])
        expected = {
            _conflict_key(field)
            for field in case.get("expected_conflicts", [])
            if _conflict_key(field)
        }
        analysis = analyses.get(case_id)
        if not isinstance(analysis, dict):
            analysis_failures.append(case_id)
            detected = set()
        else:
            detected = {
                _conflict_key(item.get("field", ""))
                for item in analysis.get("detected_conflicts", [])
                if isinstance(item, dict) and _conflict_key(item.get("field", ""))
            }

        true_positives.extend(
            {"case_id": case_id, "field": field} for field in sorted(expected & detected)
        )
        false_positives.extend(
            {"case_id": case_id, "field": field} for field in sorted(detected - expected)
        )
        false_negatives.extend(
            {"case_id": case_id, "field": field} for field in sorted(expected - detected)
        )

    tp, fp, fn = len(true_positives), len(false_positives), len(false_negatives)
    precision_denominator = tp + fp
    recall_denominator = tp + fn
    precision = tp / precision_denominator if precision_denominator else None
    recall = tp / recall_denominator if recall_denominator else None
    f1_denominator = (precision or 0) + (recall or 0)
    f1 = (2 * precision * recall / f1_denominator) if precision is not None and recall is not None and f1_denominator else None

    # Case-level false-positive rate has a well-defined negative population:
    # labelled cases whose expected_conflicts list is empty. This avoids
    # inventing a universe of all possible conflict fields for field-level TN.
    case_tp = case_fp = case_fn = case_tn = 0
    case_unscored = []
    for case in cases:
        expected_positive = bool(case.get("expected_conflicts", []))
        analysis = analyses.get(str(case["id"]))
        if not isinstance(analysis, dict):
            # An unavailable analysis is not evidence of a negative prediction.
            case_unscored.append(str(case["id"]))
            continue
        detected_items = analysis.get("detected_conflicts", [])
        predicted_positive = bool(detected_items) if isinstance(detected_items, list) else False
        if expected_positive and predicted_positive:
            case_tp += 1
        elif not expected_positive and predicted_positive:
            case_fp += 1
        elif expected_positive and not predicted_positive:
            case_fn += 1
        else:
            case_tn += 1
    case_fpr_denominator = case_fp + case_tn

    return {
        "case_set_version": case_set_version,
        "environment": environment,
        "build_sha": build_sha,
        "conflict_precision": {
            "numerator": tp,
            "denominator": precision_denominator,
            "rate_percent": round(precision * 100, 2) if precision is not None else None,
        },
        "conflict_recall": {
            "numerator": tp,
            "denominator": recall_denominator,
            "rate_percent": round(recall * 100, 2) if recall is not None else None,
        },
        "conflict_f1": {
            "numerator": 2 * tp,
            "denominator": 2 * tp + fp + fn,
            "rate_percent": round(f1 * 100, 2) if f1 is not None else None,
        },
        "case_level_confusion_matrix": {
            "true_positives": case_tp,
            "false_positives": case_fp,
            "false_negatives": case_fn,
            "true_negatives": case_tn,
            "unscored_cases": case_unscored,
            "false_positive_rate": {
                "numerator": case_fp,
                "denominator": case_fpr_denominator,
                "rate_percent": round(case_fp / case_fpr_denominator * 100, 2) if case_fpr_denominator else None,
            },
            "note": "Case-level FPR treats any detection on an expected-negative case as a false positive. Field-level TN/FPR is not reported because no closed universe of candidate fields is defined.",
        },
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "analysis_failures": analysis_failures,
    }
