"""Evaluate explicit online-payment policy conflicts against labelled PAYV1 cases.

Run from the backend directory:
    py scripts/evaluate_payment_conflicts.py
    py scripts/evaluate_payment_conflicts.py --environment staging

This is a deterministic rule evaluation, not an AI semantic-accuracy test.
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.rules.contradiction_detection import detect_payment_policy_conflict  # noqa: E402
from app.services.quality_metrics import evaluate_conflict_detection  # noqa: E402

TESTS_DIR = BACKEND_DIR / "tests"
sys.path.insert(0, str(TESTS_DIR))
from test_payment_conflict_metrics import LABELLED_PAYMENT_CASES_V1  # noqa: E402


def non_overwriting_output_path(path: Path) -> Path:
    if not path.exists():
        return path
    version = 2
    while True:
        candidate = path.with_name(f"{path.stem}-{version}{path.suffix}")
        if not candidate.exists():
            return candidate
        version += 1


def current_build_sha() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=REPO_DIR,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return os.getenv("BUILD_SHA", "unknown")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--environment", default="local")
    parser.add_argument("--output", default="payment-conflict-evaluation-results.json")
    args = parser.parse_args()

    cases = []
    analyses = {}
    case_outputs = []
    for case in LABELLED_PAYMENT_CASES_V1:
        expected = [case["conflict"]] if case["conflict"] else []
        detected = detect_payment_policy_conflict(case["text"])
        detected_fields = [detected["field"]] if detected else []
        analyses[case["id"]] = {
            "detected_conflicts": [{"field": field} for field in detected_fields]
        }
        cases.append({"id": case["id"], "expected_conflicts": expected})
        case_outputs.append({
            "case_id": case["id"],
            "input": case["text"],
            "expected_conflicts": expected,
            "detected_conflicts": detected_fields,
            "positive_quote": detected["positive_quote"] if detected else None,
            "negative_quote": detected["negative_quote"] if detected else None,
        })

    build_sha = current_build_sha()
    metrics = evaluate_conflict_detection(
        cases,
        analyses,
        case_set_version="PAYV1",
        environment=args.environment,
        build_sha=build_sha,
    )
    report = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "case_count": len(cases),
        "positive_conflict_cases": sum(bool(case["conflict"]) for case in LABELLED_PAYMENT_CASES_V1),
        "negative_control_cases": sum(not bool(case["conflict"]) for case in LABELLED_PAYMENT_CASES_V1),
        "build_sha": build_sha,
        "environment": args.environment,
        "case_outputs": case_outputs,
        "metrics": metrics,
        "review_note": (
            "Deterministic online-payment policy conflict rule only. "
            "This does not measure AI semantic understanding or other conflict classes."
        ),
    }

    output_path = non_overwriting_output_path(Path(args.output))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    precision = metrics["conflict_precision"]["rate_percent"]
    recall = metrics["conflict_recall"]["rate_percent"]
    print(f"Cases: {len(cases)} | Precision: {precision}% | Recall: {recall}%")
    print(f"False positives: {len(metrics['false_positives'])}")
    print(f"False negatives: {len(metrics['false_negatives'])}")
    print(f"Build: {build_sha}")
    print(f"Saved: {output_path.resolve()}")
    return 1 if metrics["false_positives"] or metrics["false_negatives"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
