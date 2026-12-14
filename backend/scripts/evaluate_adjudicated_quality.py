"""Evaluate independently adjudicated semantic-quote and missing-gap CSVs.

Only rows explicitly marked ADJUDICATED are included. Field lists in the gap
CSV are semicolon-separated. This tool never treats literal quote presence as
semantic support and never treats pending/blank labels as negative examples.
"""
import argparse
import csv
import json
from pathlib import Path


def read_rows(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def yes(value):
    return str(value or "").strip().lower() in {"yes", "true", "1", "supported", "covered"}


def field_set(value):
    return {part.strip() for part in str(value or "").split(";") if part.strip()}


def evaluate_quotes(rows):
    adjudicated = [
        row for row in rows
        if row.get("adjudication_status", "").strip().upper() == "ADJUDICATED"
        and row.get("adjudicated_semantic_support", "").strip().lower() in {"yes", "no"}
    ]
    supported = sum(yes(row["adjudicated_semantic_support"]) for row in adjudicated)
    literal_yes = sum(yes(row.get("literal_substring_present")) for row in adjudicated)
    return {
        "adjudicated_count": len(adjudicated),
        "semantic_support_count": supported,
        "semantic_support_rate_percent": round(100 * supported / len(adjudicated), 2) if adjudicated else None,
        "literal_substring_present_count": literal_yes,
        "pending_or_unlabelled_count": len(rows) - len(adjudicated),
        "interpretation": "Semantic support is based only on adjudicated reviewer labels; literal substring presence is reported separately.",
    }


def evaluate_gaps(rows):
    adjudicated = [
        row for row in rows
        if row.get("adjudication_status", "").strip().upper() == "ADJUDICATED"
        and row.get("adjudicated_applicable_missing_fields", "").strip()
    ]
    # Include case_id in each metric key so the same field missing in two
    # different cases counts twice (micro-average over field instances).
    applicable = set()
    detected = set()
    covered = set()
    missed = set()
    false_positive = set()
    case_results = []
    for row in adjudicated:
        expected = field_set(row.get("adjudicated_applicable_missing_fields"))
        actual = field_set(row.get("detected_missing_fields"))
        case_id = row.get("case_id", "")
        applicable.update((case_id, field) for field in expected)
        detected.update((case_id, field) for field in actual)
        covered.update((case_id, field) for field in expected & actual)
        missed.update((case_id, field) for field in expected - actual)
        false_positive.update((case_id, field) for field in actual - expected)
        case_results.append({
            "case_id": row.get("case_id", ""),
            "applicable_count": len(expected),
            "detected_count": len(actual),
            "covered_count": len(expected & actual),
            "missed_fields": sorted(expected - actual),
            "false_positive_fields": sorted(actual - expected),
        })
    precision = len(covered) / len(detected) if detected else (1.0 if not applicable else 0.0)
    recall = len(covered) / len(applicable) if applicable else None
    return {
        "adjudicated_case_count": len(adjudicated),
        "applicable_field_count": len(applicable),
        "detected_field_count": len(detected),
        "covered_field_count": len(covered),
        "missed_field_count": len(missed),
        "false_positive_field_count": len(false_positive),
        "field_precision_percent": round(100 * precision, 2),
        "field_recall_percent": round(100 * recall, 2) if recall is not None else None,
        "pending_or_unlabelled_count": len(rows) - len(adjudicated),
        "case_results": case_results,
        "interpretation": "Field-level set coverage over independently adjudicated cases only; field names must be normalized consistently before adjudication.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quotes", required=True, help="Quote adjudication CSV")
    parser.add_argument("--gaps", required=True, help="Gap adjudication CSV")
    parser.add_argument("--output", default="bl06-adjudicated-quality-results.json")
    args = parser.parse_args()
    report = {
        "quote_semantics": evaluate_quotes(read_rows(args.quotes)),
        "gap_coverage": evaluate_gaps(read_rows(args.gaps)),
    }
    Path(args.output).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
