from app.rules.contradiction_detection import detect_membership_price_conflict
from app.rules.question_generation import (
    canonical_gap,
    generate_questions_for_blockers,
)
from app.rules.gap_detection import detect_missing_fields
from app.rules.readiness_score import calculate_readiness_score


CONFLICTING_BRIEF = (
    "The fitness app should include membership management. "
    "The monthly membership subscription should cost ₹999 per month. "
    "The approved monthly membership price is ₹1,499."
)


def test_detects_conflicting_membership_prices():
    conflict = detect_membership_price_conflict(CONFLICTING_BRIEF)
    assert conflict is not None
    assert conflict["field"] == "Membership subscription price"
    assert "₹999" in conflict["positive_quote"]
    assert "₹1,499" in conflict["negative_quote"]


def test_does_not_flag_one_membership_price():
    brief = "The app includes membership management with a monthly membership fee of ₹1,499."
    assert detect_membership_price_conflict(brief) is None


def test_does_not_confuse_project_budget_with_membership_price():
    brief = (
        "The project budget is ₹2,00,000. "
        "The monthly membership subscription fee is ₹1,499."
    )
    assert detect_membership_price_conflict(brief) is None


def test_membership_price_has_its_own_canonical_gap():
    assert canonical_gap("Membership subscription price") == "membership_price"
    assert canonical_gap("Project budget") == "budget"


def test_membership_price_question_is_not_a_budget_question():
    missing = [{
        "field": "Membership subscription price",
        "priority": "high",
    }]
    questions = generate_questions_for_blockers(
        missing, [], [], project_type="mobile_app"
    )
    assert len(questions) == 1
    assert questions[0]["linked_gap"] == "Membership subscription price"
    assert "membership" in questions[0]["question"].casefold()
    assert "budget" not in questions[0]["question"].casefold()


def test_conflicting_membership_price_remains_missing():
    checklist = {
        "fields": [{
            "field": "membership_price",
            "label": "Membership subscription price",
            "critical": True,
        }]
    }
    missing = detect_missing_fields(
        {"membership_price": "₹1,499"},
        checklist,
        CONFLICTING_BRIEF,
    )
    assert len(missing) == 1
    assert missing[0]["field"] == "membership_price"


def test_single_explicit_membership_price_resolves_price_gap():
    checklist = {
        "fields": [{
            "field": "membership_price",
            "label": "Membership subscription price",
            "critical": True,
        }]
    }
    brief = "The app includes membership management with a monthly membership fee of ₹1,499."
    missing = detect_missing_fields({"membership_price": ""}, checklist, brief)
    assert missing == []


def test_unresolved_membership_price_reduces_readiness():
    checklist = {
        "fields": [{
            "field": "membership_price",
            "label": "Membership subscription price",
            "critical": True,
        }]
    }
    result = calculate_readiness_score(
        checklist,
        [{"field": "membership_price"}],
        "The app includes membership management.",
    )
    assert result["score"] == 0
    assert result["resolved_fields"] == 0
    assert result["total_fields"] == 1
    assert "Membership subscription price" in result["critical_unresolved"]

def test_does_not_flag_trainer_count_as_second_price():
    brief = (
        "The monthly membership subscription costs \u20b9999 "
        "and supports 2 trainers."
    )
    assert detect_membership_price_conflict(brief) is None


def test_does_not_flag_duration_as_second_price():
    brief = "The monthly membership fee is \u20b9999 for 12 months."
    assert detect_membership_price_conflict(brief) is None

def test_unrelated_project_budget_does_not_resolve_membership_price():
    checklist = {
        "fields": [{
            "field": "membership_price",
            "label": "Membership subscription price",
            "critical": True,
        }]
    }
    rupee = chr(0x20B9)
    brief = (
        "The app offers monthly membership. "
        f"The project budget is {rupee}200000."
    )
    missing = detect_missing_fields(
        {"membership_price": ""},
        checklist,
        brief,
    )
    assert any(item["field"] == "membership_price" for item in missing)


def test_undecided_membership_price_remains_missing():
    checklist = {
        "fields": [{
            "field": "membership_price",
            "label": "Membership subscription price",
            "critical": True,
        }]
    }
    rupee = chr(0x20B9)
    brief = (
        "The monthly membership fee is to be decided. "
        f"The project budget is {rupee}200000."
    )
    missing = detect_missing_fields(
        {"membership_price": ""},
        checklist,
        brief,
    )
    assert any(item["field"] == "membership_price" for item in missing)


def test_explicit_membership_price_resolves_with_correct_encoding():
    checklist = {
        "fields": [{
            "field": "membership_price",
            "label": "Membership subscription price",
            "critical": True,
        }]
    }
    rupee = chr(0x20B9)
    brief = f"The monthly membership fee is {rupee}1499."
    missing = detect_missing_fields(
        {"membership_price": ""},
        checklist,
        brief,
    )
    assert not any(item["field"] == "membership_price" for item in missing)
