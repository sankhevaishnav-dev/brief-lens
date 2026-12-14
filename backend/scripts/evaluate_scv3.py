"""Run the SCV3 candidate set without hiding unsupported detector coverage.

The markdown benchmark remains the human-readable source of truth. This runner
parses its 38 case rows, executes only adapters that currently exist, and
reports unsupported cases separately from measured predictions.
"""
import argparse
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.rules.contradiction_detection import (  # noqa: E402
    detect_payment_policy_conflict,\n    detect_page_count_conflict,
    detect_scope_conflicts,
)
from app.rules.vague_terms import has_conflicting_deadlines, extract_deadline_dates
from app.services.quality_metrics import evaluate_conflict_detection  # noqa: E402

BENCHMARK = REPO_DIR / "docs" / "SCV3-labelled-benchmark.md"

# Only cases whose exact wording exercises a currently implemented rule are
# scored. A broad category name is not evidence that the entire category is
# supported. The rest remain visible as unsupported rather than being scored
# as empty predictions.
SUPPORTED_CASE_IDS = {"D01", "D02", "D03", "D04", "D05", "O02", "O05", "I01", "I04", "R04", "R01", "R03", "R05", "S01", "S02", "S03", "S04", "S05", "A04", "R02", "N01", "N02", "N03", "N04", "N05", "N06", "N07", "N08"}
EXPECTED_FIELDS = {
    "D02": ["Deadline"],
    "O05": ["Payment method"],
    "I01": ["External integrations"],
    "I04": ["External integrations"],
    "R04": ["Deadline"],\n    "R01": ["Page count"],\n    "R03": ["Pickup"],\n    "R05": ["Authentication"],
    "O02": ["Online ordering"],
    "A04": ["Authentication"],
    "R02": ["Payment method"],
    "S01": ["Online ordering"],
    "S02": ["Authentication"],
    "S03": ["Table booking"],
    "S04": ["Delivery"],
    "S05": ["Booking and cancellation rules"],
}


def parse_cases():
    cases = []
    for line in BENCHMARK.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or line.startswith("|---") or line.startswith("| ID"):
            continue
        cells = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(cells) != 5 or not re.fullmatch(r"[DSOAIRN]\d{2}", cells[0]):
            continue
        case_id, category, text, label, rationale = cells
        cases.append({
            "id": case_id,
            "category": category,
            "text": text,
            "label": label,
            "rationale": rationale,
        })
    return cases



def run_available_detectors(text: str) -> list[dict]:
    """Run every currently available deterministic detector on one input."""
    detected = detect_scope_conflicts(text)\n    page_count = detect_page_count_conflict(text)\n    if page_count:\n        detected.append(page_count)
    payment = detect_payment_policy_conflict(text)
    if payment:
        detected.append(payment)
    if has_conflicting_deadlines(text):
        dates = extract_deadline_dates(text)
        detected.append({
            "field": "Deadline",
            "positive_quote": dates[0] if dates else None,
            "negative_quote": dates[-1] if len(dates) > 1 else None,
        })
    return detected

def build_sha():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_DIR, text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return os.getenv("BUILD_SHA", "unknown")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--environment", default="local")
    parser.add_argument("--output", default="scv3-evaluation-results.json")
    args = parser.parse_args()

    candidates = parse_cases()
    if len(candidates) != 38:
        raise SystemExit(f"Expected 38 SCV3 rows; parsed {len(candidates)}")

    measured_cases, analyses, case_outputs, unsupported = [], {}, [], []
    for case in candidates:
        case_id, category, text, label = (
            case["id"], case["category"], case["text"], case["label"]
        )
        # Execute the currently implemented deterministic detectors against
        # every benchmark input so the raw diagnostic report contains all 38
        # observed outputs. This does NOT make unsupported categories scored:
        # only explicitly validated case IDs enter the metric denominator.
        detected = run_available_detectors(text)

        supported = case_id in SUPPORTED_CASE_IDS
        if not supported:
            unsupported.append({
                "case_id": case_id,
                "category": category,
                "reason": (
                    "Input was executed through available generic detectors, "
                    "but this exact case/category has no validated scoring adapter."
                ),
            })

        expected = EXPECTED_FIELDS.get(case_id, []) if supported else []
        if supported:
            measured_cases.append({"id": case_id, "expected_conflicts": expected})
            analyses[case_id] = {
                "detected_conflicts": [{"field": item["field"]} for item in detected]
            }

        case_outputs.append({
            "case_id": case_id, "category": category,
            "status": "evaluated" if supported else "diagnostic_unsupported",
            "expected": label,
            "expected_conflicts": expected,
            "detected_conflicts": [item["field"] for item in detected],
            "quotes": [
                {"field": item["field"], "positive_quote": item.get("positive_quote"),
                 "negative_quote": item.get("negative_quote")}
                for item in detected
            ],
        })

    sha = build_sha()
    metrics = evaluate_conflict_detection(
        measured_cases, analyses, case_set_version="SCV3-candidate",
        environment=args.environment, build_sha=sha,
    )
    category_summary = {}
    for case in candidates:
        item = category_summary.setdefault(case["category"], {"total": 0, "evaluated": 0, "unsupported": 0})
        item["total"] += 1
        item["evaluated" if case["id"] in SUPPORTED_CASE_IDS else "unsupported"] += 1

    report = {
        "benchmark_version": "SCV3-candidate",
        "evaluation_mode": "tuned diagnostic retest; not an unbiased holdout",
        "benchmark_case_count": len(candidates),
        "evaluated_case_count": len(measured_cases),
        "unsupported_case_count": len(unsupported),
        "category_support": category_summary,
        "unsupported_cases": unsupported,
        "run_at": datetime.now(timezone.utc).isoformat(),
        "environment": args.environment,
        "build_sha": sha,
        "case_outputs": case_outputs,
        "metrics": metrics,
        "limitations": [
            "Candidate labels have not yet been independently adjudicated.",
            "This run follows detector changes informed by the prior SCV3 diagnostic output; it is a tuned retest, not an unbiased holdout result.",
            "Metrics cover only cases with an available adapter; unsupported cases are not counted as passes.",
            "Only explicitly enumerated case IDs are scored; category-level support is not implied by a single evaluated case.",
            "The existing scope detector and payment detector are separate rule systems; this report does not measure semantic quote correctness or gap coverage.",
            "Some supported-category formulations may be missed; false negatives remain visible in the metrics.",
        ],
    }
    requested = Path(args.output)
    output = requested
    suffix = 2
    while output.exists():
        output = requested.with_name(f"{requested.stem}-{suffix}{requested.suffix}")
        suffix += 1
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SCV3 cases: {len(candidates)} | evaluated: {len(measured_cases)} | unsupported: {len(unsupported)}")
    print(f"Precision: {metrics['conflict_precision']['rate_percent']}% | Recall: {metrics['conflict_recall']['rate_percent']}% | F1: {metrics['conflict_f1']['rate_percent']}%")
    print(f"Saved: {output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
