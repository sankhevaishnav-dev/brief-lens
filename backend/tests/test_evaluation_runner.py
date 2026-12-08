from pathlib import Path

from scripts.run_evaluation import evaluate_case, non_overwriting_output_path


def test_keeps_requested_path_when_it_does_not_exist(tmp_path):
    requested = tmp_path / "evaluation-results.json"

    assert non_overwriting_output_path(requested) == requested


def test_uses_next_available_version_without_overwriting(tmp_path):
    requested = tmp_path / "evaluation-results.json"
    requested.write_text("first run", encoding="utf-8")
    (tmp_path / "evaluation-results-2.json").write_text("second run", encoding="utf-8")

    result = non_overwriting_output_path(requested)

    assert result == tmp_path / "evaluation-results-3.json"
    assert requested.read_text(encoding="utf-8") == "first run"
    assert (tmp_path / "evaluation-results-2.json").read_text(encoding="utf-8") == "second run"



def test_evaluator_passes_yearless_deadline_regression_when_kept_unclear():
    request_text = "Build a 4-page website for my consultancy. Launch by 15 December."
    output = {
        "project_type": "website",
        "requirements": [{
            "text": "Project deadline requires a complete calendar date",
            "status": "Unclear",
            "source_quote": "by 15 December",
        }],
        "project_details": {"deadline": ""},
        "critical_blockers": ["Project deadline must be confirmed."],
    }
    checks = evaluate_case("T11", request_text, output)
    assert checks
    assert all(item["passed"] for item in checks)


def test_evaluator_fails_when_a_confirmed_quote_is_not_in_original_input():
    request_text = "Build a bakery website."
    output = {
        "project_type": "website",
        "requirements": [{
            "text": "Online payments",
            "status": "Confirmed",
            "source_quote": "Use Stripe for payments.",
        }],
        "project_details": {},
    }
    checks = evaluate_case("T03", request_text, output)
    assert any(not item["passed"] for item in checks if item["check"] == "all_source_quotes_are_exact_substrings")
    assert any(not item["passed"] for item in checks if item["check"] == "confirmed_requirements_have_verified_quotes")


def test_evaluator_checks_expected_fields_for_mobile_template():
    output = {
        "project_type": "mobile_app",
        "requirements": [],
        "project_details": {"platforms": [], "features": []},
    }
    checks = evaluate_case("T22", "Create an Android and iOS mobile app.", output)
    template_check = next(item for item in checks if item["check"] == "template_contains_expected_fields")
    assert template_check["passed"] is True


def test_evaluator_requires_deadline_conflicts_to_remain_unresolved():
    output = {
        "project_type": "website",
        "requirements": [{
            "text": "Project deadline",
            "status": "Unclear",
            "source_quote": "The deadline is now 20 December 2026",
        }],
        "project_details": {"deadline": "TBC"},
        "critical_blockers": ["Conflicting project deadline must be confirmed."],
    }
    checks = evaluate_case(
        "T12",
        "Build the website by 15 December 2026. The deadline is now 20 December 2026.",
        output,
    )
    assert all(item["passed"] for item in checks)


def test_evaluator_requires_payment_and_feature_conflicts_to_remain_unresolved():
    payment_output = {
        "project_type": "ecommerce",
        "requirements": [{
            "text": "Payment policy",
            "status": "Unclear",
            "source_quote": "Do not enable online payments.",
        }],
        "project_details": {},
        "critical_blockers": ["Conflicting online-payment instructions."],
    }
    payment_checks = evaluate_case(
        "T13",
        "Build an online store. Do not enable online payments. We want customers to pay online at checkout.",
        payment_output,
    )
    assert all(item["passed"] for item in payment_checks)

    feature_output = {
        "project_type": "website",
        "requirements": [{
            "text": "Contact form scope",
            "status": "Unclear",
            "source_quote": "Do not include a contact form.",
        }],
        "project_details": {},
        "critical_blockers": ["Contact form scope must be confirmed."],
    }
    feature_checks = evaluate_case(
        "T23",
        "Build a website. Include a contact form. Do not include a contact form.",
        feature_output,
    )
    assert all(item["passed"] for item in feature_checks)
