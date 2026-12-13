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
    detect_payment_policy_conflict,
    detect_scope_conflicts,
)
from app.services.quality_metrics import evaluate_conflict_detection  # noqa: E402

BENCHMARK = REPO_DIR / "docs" / "SCV3-labelled-benchmark.md"

# Scope adapter categories are supported only as a first-pass deterministic
# adapter. Date and paired-history categories have no adapter in this build.
SUPPORTED_CATEGORIES = {
    "scope",
    "ordering-payment-delivery",
    "authentication-access",
    "integration-platform",
    "negative-control",
}
SCOPE_FIELDS = {
    "scope", "ordering-payment-delivery", "authentication-access",
    "integration-platform", "negative-control",
}


def parse_cases():
    cases = []
    for line in BENCHMARK.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or line.startswith("|---") or line.startswith("| ID"):
            continue
        cells = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(cells) != 5 or not re.fullmatch(r"[DSO AIRN]\d{2}".replace(" ", ""), cells[0]):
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
        if category not in SUPPORTED_CATEGORIES:
            unsupported.append({"case_id": case_id, "category": category,
                                "reason": "No date or paired client-reply adapter is implemented."})
            case_outputs.append({"case_id": case_id, "category": category,
                                 "status": "unsupported", "expected": label,
                                 "detected_conflicts": []})
            continue

        detected = []
        if category in SCOPE_FIELDS:
            detected.extend(detect_scope_conflicts(text))
        if category == "ordering-payment-delivery" or case_id == "N02":
            payment = detect_payment_policy_conflict(text)
            if payment:
                detected.append(payment)

        expected = []
        if label == "conflict":
            if case_id == "O05":
                expected = ["Payment method"]
            elif category in SCOPE_FIELDS:
                # Benchmark labels represent a case-level conflict; the
                # expected field is inferred from the case's stated subject.
                subject_map = {
                    "S01": "Online ordering", "S02": "Authentication",
                    "S03": "Table booking", "S04": "Delivery",
                    "S05": "Booking and cancellation rules",
                    "S06": "Payment method", "O02": "Online ordering",
                    "A01": "Authentication", "A04": "Authentication",
                    "I01": "External integrations", "I04": "External integrations",
                }
                expected = [subject_map[case_id]] if case_id in subject_map else []
        measured_cases.append({"id": case_id, "expected_conflicts": expected})
        analyses[case_id] = {
            "detected_conflicts": [{"field": item["field"]} for item in detected]
        }
        case_outputs.append({
            "case_id": case_id, "category": category, "status": "evaluated",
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
        item["evaluated" if case["category"] in SUPPORTED_CATEGORIES else "unsupported"] += 1

    report = {
        "benchmark_version": "SCV3-candidate",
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
            "Metrics cover only cases with an available adapter; unsupported cases are not counted as passes.",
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
    # Candidate benchmark is diagnostic: misses and unsupported categories
    # should produce evidence, not fail CI before adjudication/tuning.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
