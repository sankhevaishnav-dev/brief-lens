from app.services.ai_service import normalize_blank_brief_fields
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



def test_blank_editable_brief_fields_are_explicitly_tbc():
    result = normalize_blank_brief_fields({
        "project_overview": "",
        "scope": None,
        "timeline": "  ",
        "budget": "Client confirmed no budget cap",
    })
    assert result == {
        "project_overview": "TBC",
        "scope": "TBC",
        "timeline": "TBC",
        "budget": "Client confirmed no budget cap",
    }
