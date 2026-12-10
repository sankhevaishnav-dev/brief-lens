"""Evaluate the deterministic scope-conflict detector against labelled cases.

Run from the backend directory:
    py scripts/evaluate_conflicts.py
    py scripts/evaluate_conflicts.py --environment staging

This does not call an AI provider. It records per-case expected/detected fields
and precision/recall with a versioned, non-overwriting JSON report.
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

from app.rules.contradiction_detection import detect_scope_conflicts  # noqa: E402
from app.services.quality_metrics import evaluate_conflict_detection  # noqa: E402

# Load the single source of truth used by the detector's regression tests.
TESTS_DIR = BACKEND_DIR / "tests"
sys.path.insert(0, str(TESTS_DIR))
from test_scope_conflicts import LABELLED_SCOPE_CASES_V1  # noqa: E402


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
    parser.add_argument("--output", default="conflict-evaluation-results.json")
    args = parser.parse_args()

    cases = []
    analyses = {}
    case_outputs = []
    for case in LABELLED_SCOPE_CASES_V1:
        expected = [case["conflict"]] if case["conflict"] else []
        detected = detect_scope_conflicts(case["text"])
        analyses[case["id"]] = {
            "detected_conflicts": [{"field": item["field"]} for item in detected]
        }
        cases.append({"id": case["id"], "expected_conflicts": expected})
        case_outputs.append({
            "case_id": case["id"],
            "input": case["text"],
            "expected_conflicts": expected,
            "detected_conflicts": [item["field"] for item in detected],
            "positive_quotes": [item["positive_quote"] for item in detected],
            "negative_quotes": [item["negative_quote"] for item in detected],
        })

    build_sha = current_build_sha()
    metrics = evaluate_conflict_detection(
        cases,
        analyses,
        case_set_version="SCV1",
        environment=args.environment,
        build_sha=build_sha,
    )
    report = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "case_count": len(cases),
        "build_sha": build_sha,
        "environment": args.environment,
        "case_outputs": case_outputs,
        "metrics": metrics,
        "review_note": (
            "Deterministic scope-conflict detector evaluation only. "
            "This does not measure AI semantic understanding or payment-policy conflicts."
        ),
    }

    requested = Path(args.output)
    output_path = non_overwriting_output_path(requested)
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
