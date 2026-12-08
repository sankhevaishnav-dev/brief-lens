"""Run the labelled Round 2 evaluation set against the configured Gemini model.

From the backend directory:
    py scripts/run_evaluation.py
    py scripts/run_evaluation.py --case T04
    py scripts/run_evaluation.py --output evaluation-results.json

This makes real model requests and may incur provider usage charges. Results are
raw observations for human review; this script does not assign pass/fail scores.
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.services.ai_service import analyze_with_ai  # noqa: E402
from app.routes.briefs import PROJECT_TERMS  # noqa: E402


def non_overwriting_output_path(path: Path) -> Path:
    """Return an unused path so a new run never destroys earlier evidence."""
    if not path.exists():
        return path

    version = 2
    while True:
        candidate = path.with_name(f"{path.stem}-{version}{path.suffix}")
        if not candidate.exists():
            return candidate
        version += 1


CASES = [
    ("T01", "Build a 5-page portfolio website with a gallery and contact form. Launch by 20 December 2026. The client will provide all text and images."),
    ("T02", "Build a modern website quickly."),
    ("T03", "I need a website for my small business."),
    ("T04", "Need a website for my bakery, modern look, online orders, by next month."),
    ("T05", "Build a website with no online payment functionality."),
    ("T06", "Build a 5-page website with a blog and contact form by 15 December."),
    ("T07", "Create a website with a simple, premium design."),
    ("T08", "Build a website for our restaurant with table booking."),
    ("T09", "Build a website for our business."),
    ("T10", "Hello, how are you?"),
    ("T11", "Build a 4-page website for my consultancy. Launch by 15 December."),
    ("T12", "Build the website by 15 December 2026. The deadline is now 20 December 2026."),
    ("T13", "Build an online store. Do not enable online payments. We want customers to pay online at checkout."),
    ("T14", "Create an e-commerce website for handmade products. Customers can browse product variants and pay online. We will deliver orders within Pune. Launch by 30 January 2027."),
    ("T15", "Build a restaurant booking system. Reservations are for parties of 2 to 8, with 90-minute slots from 6pm to 10pm. Customers receive email confirmations. No deposits are required."),
    ("T16", "Create a fitness class booking platform. Classes run weekdays at 6am and 7am, capacity is 20, and members can cancel up to 4 hours before class."),
    ("T17", "Build an inventory management system for 2 warehouses. Track SKUs, barcodes, stock levels, low-stock alerts and stock adjustments."),
    ("T18", "Create an analytics dashboard showing monthly revenue, active users and conversion rate from Stripe and GA4 data. Refresh daily. Managers can export CSV."),
    ("T19", "Develop a REST API for customer accounts with GET and POST endpoints, OAuth2 authentication, JSON schemas, a 100 requests/minute rate limit and OpenAPI documentation."),
    ("T20", "Build a customer portal where clients sign in, view invoices and download files. Admins manage accounts; customers can only view their own records."),
    ("T21", "Build a Windows desktop invoicing application for Windows 11. It must work offline, store drafts locally, sync when online and install using a signed installer."),
    ("T22", "Create an Android and iOS mobile app for booking fitness classes. Members can view schedules, reserve classes and cancel bookings."),
    ("T23", "Build a website. Include a contact form. Do not include a contact form."),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=[case_id for case_id, _ in CASES])
    parser.add_argument(
        "--output",
        default="evaluation-results.json",
        help="Output JSON path (default: evaluation-results.json)",
    )
    args = parser.parse_args()

    selected = [case for case in CASES if not args.case or case[0] == args.case]
    results = []

    print(f"Running {len(selected)} labelled case(s) with model: {os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')}")
    print("These are live Gemini requests and may incur API usage charges.")

    for case_id, request_text in selected:
        print(f"\n[{case_id}] Analysing...")
        started = time.perf_counter()
        record = {
            "case_id": case_id,
            "input": request_text,
            "started_at": datetime.now(timezone.utc).isoformat(),
        }
        try:
            if case_id == "T10":
                # Match the route-level preflight check without spending a Gemini request.
                record["status"] = "expected_rejection" if not PROJECT_TERMS.search(request_text) else "unexpected_acceptance"
                record["validation_detail"] = (
                    "Input rejected by the same project-term check used by POST /api/briefs/analyze."
                    if record["status"] == "expected_rejection"
                    else "Input unexpectedly matched a project term."
                )
            else:
                output = analyze_with_ai(request_text)
                record["status"] = "completed"
                record["output"] = output
        except Exception as exc:  # Preserve provider and validation failures as evidence.
            record["status"] = "error"
            record["error_type"] = type(exc).__name__
            record["error"] = str(exc)
        record["duration_seconds"] = round(time.perf_counter() - started, 3)
        results.append(record)
        print(f"[{case_id}] {record['status']} in {record['duration_seconds']}s")
        if record["status"] == "error":
            print(f"  {record['error_type']}: {record['error']}")

    report = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "model": os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        "case_count": len(results),
        "completed_count": sum(item["status"] == "completed" for item in results),
        "expected_rejection_count": sum(item["status"] == "expected_rejection" for item in results),
        "error_count": sum(item["status"] in ("error", "unexpected_acceptance") for item in results),
        "results": results,
        "review_note": "Raw model outputs only. Compare manually with docs/evaluation-set.md; no pass/fail or accuracy score is inferred.",
    }
    requested_output_path = Path(args.output)
    output_path = non_overwriting_output_path(requested_output_path)
    if output_path != requested_output_path:
        print(f"Output already exists; preserving it and writing this run to: {output_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved raw evaluation results to: {output_path.resolve()}")
    print("Review every output against docs/evaluation-set.md before calculating metrics.")
    return 1 if report["error_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
