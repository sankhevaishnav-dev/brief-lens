from app.rules.requirement_normalization import (
    deduplicate_requirements,
    extract_explicit_page_count,
)
from app.rules.vague_terms import has_conflicting_deadlines


def requirement(text, status="Confirmed", quote=""):
    return {
        "text": text,
        "status": status,
        "source_quote": quote,
        "verification_status": "quote_found" if quote else "quote_not_found",
        "reason": "",
    }


def test_deduplicates_repeated_confirmed_requirements():
    result = deduplicate_requirements([
        requirement("Include a contact form", quote="a contact form"),
        requirement("Include a contact form", quote="include a contact form"),
    ])
    assert len(result) == 1
    assert result[0]["source_quote"] == "a contact form"


def test_unclear_duplicate_takes_precedence_over_confirmed():
    result = deduplicate_requirements([
        requirement("Project deadline", quote="by 15 December 2026"),
        requirement("Project deadline", "Unclear"),
    ])
    assert len(result) == 1
    assert result[0]["status"] == "Unclear"


def test_extracts_page_count_from_compound_phrase():
    assert extract_explicit_page_count(
        "Build a professional 3-page photography portfolio website."
    ) == "3 pages"


def test_page_count_is_empty_when_not_explicit():
    assert extract_explicit_page_count("Build a business website.") == ""


def test_detects_two_conflicting_deadline_dates():
    assert has_conflicting_deadlines(
        "Launch the project by 15 December 2026. The deadline is 30 December 2026."
    )


def test_does_not_flag_single_deadline_date():
    assert not has_conflicting_deadlines(
        "Launch the project by 15 December 2026."
    )


def test_detects_conflicting_deadlines_without_years():
    assert has_conflicting_deadlines(
        "Build a website by 15 December. The final delivery deadline is 20 December."
    )


def test_does_not_confuse_explicit_milestone_with_final_deadline():
    assert not has_conflicting_deadlines(
        "Complete the design milestone by 15 December. Final delivery deadline is 20 December."
    )


def test_detects_conflicting_deadlines_with_mixed_date_formats():
    assert has_conflicting_deadlines(
        "Launch by 15 December 2026. Final delivery deadline is December 20, 2026."
    )


def test_explicit_page_count_does_not_remain_an_open_page_count_gap():
    from app.rules.question_generation import canonical_gap

    source = "Build a website for a bakery with 4 pages, online ordering, and a contact form."
    page_count = extract_explicit_page_count(source)
    missing = [
        {"field": "Number of pages", "value": "TBC", "priority": "high"},
        {"field": "Payment method", "value": "TBC", "priority": "high"},
    ]
    if page_count:
        missing = [item for item in missing if canonical_gap(item["field"]) != "pages"]

    assert page_count == "4 pages"
    assert [item["field"] for item in missing] == ["Payment method"]
