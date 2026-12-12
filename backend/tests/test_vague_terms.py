from app.rules.vague_terms import (
    apply_vague_terms_to_requirements,
    detect_vague_terms,
)
from app.services.ai_service import (
    sanitize_deliverable_descriptions,
    sanitize_subjective_design_preferences,
)


def test_detects_modern_and_quickly():
    request = "Build a modern website quickly."

    result = detect_vague_terms(request)

    detected = [item["term"] for item in result]

    assert "modern" in detected
    assert "quickly" in detected


def test_vague_terms_are_marked_unclear():
    request = "Create a simple, user-friendly website."

    result = detect_vague_terms(request)

    assert len(result) == 2

    for item in result:
        assert item["status"] == "Unclear"


def test_no_vague_terms():
    request = "Build a 5-page website with a contact form."

    result = detect_vague_terms(request)

    assert result == []


def test_preserves_exact_source_quote():
    request = "Build a Modern website."

    result = detect_vague_terms(request)

    assert len(result) == 1
    assert result[0]["source_quote"] == "Modern"


def test_marks_existing_requirement_unclear_without_adding_duplicate():
    requirements = [{
        "text": "Create a simple website design",
        "status": "Confirmed",
        "source_quote": "Create a simple",
        "verification_status": "quote_found",
        "reason": "",
    }]
    vague_results = detect_vague_terms("Create a simple website design.")

    result = apply_vague_terms_to_requirements(requirements, vague_results)

    assert len(result) == 1
    assert result[0]["status"] == "Unclear"
    assert result[0]["source_quote"] == "Create a simple"
    assert result[0]["reason"] == "The expected level of simplicity is unclear."


def test_vague_term_matching_is_case_insensitive_and_word_bounded():
    requirements = [{
        "text": "Build a simpleton-themed website",
        "status": "Confirmed",
        "source_quote": "simpleton-themed",
        "verification_status": "quote_found",
        "reason": "",
    }]
    vague_results = detect_vague_terms("Build a simpleton-themed website.")

    result = apply_vague_terms_to_requirements(requirements, vague_results)

    assert len(result) == 1
    assert result[0]["status"] == "Confirmed"


def test_relative_deadline_is_detected_as_unclear():
    request = "Need a bakery website by next month."

    result = detect_vague_terms(request)

    deadline_item = next(item for item in result if item["term"] == "next month")
    assert deadline_item["source_quote"] == "next month"
    assert deadline_item["status"] == "Unclear"
    assert "exact calendar date" in deadline_item["reason"]


def test_relative_deadline_downgrades_existing_requirement_without_duplicate():
    requirements = [{
        "text": "Project deadline",
        "status": "Confirmed",
        "source_quote": "by next month",
        "verification_status": "quote_found",
        "reason": "",
    }]
    vague_results = detect_vague_terms("Finish the website by next month.")

    result = apply_vague_terms_to_requirements(requirements, vague_results)

    assert len(result) == 1
    assert result[0]["status"] == "Unclear"
    assert result[0]["source_quote"] == "by next month"


def test_exact_calendar_date_is_not_treated_as_relative_deadline():
    request = "Launch the website by 15 December 2026."

    result = detect_vague_terms(request)

    assert not any(item["term"] in {"next month", "next week", "soon"} for item in result)


def test_quickly_is_detected_as_an_ambiguous_deadline():
    from app.rules.vague_terms import has_ambiguous_deadline

    request = "Build a modern website quickly."

    assert has_ambiguous_deadline(request) is True
    assert any(item["term"] == "quickly" for item in detect_vague_terms(request))



def test_premium_is_detected_as_a_subjective_design_term():
    request = "Create a website with a premium design."

    result = detect_vague_terms(request)

    premium = next(item for item in result if item["term"] == "premium")
    assert premium["source_quote"] == "premium"
    assert premium["status"] == "Unclear"
    assert "subjective" in premium["reason"]


def test_premium_term_downgrades_existing_design_requirement():
    requirements = [{
        "text": "Premium design",
        "status": "Confirmed",
        "source_quote": "premium design",
        "verification_status": "quote_found",
        "reason": "",
    }]
    vague_results = detect_vague_terms("Create a website with a premium design.")

    result = apply_vague_terms_to_requirements(requirements, vague_results)

    assert len(result) == 1
    assert result[0]["status"] == "Unclear"
    assert "subjective" in result[0]["reason"]


def test_subjective_style_word_does_not_become_project_design_specification():
    request = "Create a premium, modern website."
    vague_results = detect_vague_terms(request)
    project_details = {"design_preferences": "Luxury minimalist design"}

    result = sanitize_subjective_design_preferences(project_details, vague_results)

    assert result["design_preferences"] == ""


def test_subjective_style_word_in_deliverable_is_replaced_with_clarification():
    request = "Create a premium website."
    vague_results = detect_vague_terms(request)
    deliverables = [{
        "item": "Website design",
        "desc": "A premium, modern visual design",
    }]

    result = sanitize_deliverable_descriptions(deliverables, vague_results)

    assert result[0]["desc"] == "Design specifications need client clarification."


def test_unrelated_deliverables_are_preserved_when_no_subjective_term_is_present():
    vague_results = detect_vague_terms("Create a premium website.")
    deliverables = [{
        "item": "Contact form",
        "desc": "A contact form with name, email, and message fields",
    }]

    result = sanitize_deliverable_descriptions(deliverables, vague_results)

    assert result[0]["desc"] == "A contact form with name, email, and message fields"


def test_design_preferences_are_preserved_when_request_has_no_subjective_style_word():
    vague_results = detect_vague_terms("Create a 5-page website with a contact form.")
    project_details = {"design_preferences": "Blue and white colour palette"}

    result = sanitize_subjective_design_preferences(project_details, vague_results)

    assert result["design_preferences"] == "Blue and white colour palette"


def test_modern_and_quickly_leave_only_clear_website_core_confirmed():
    request = "Build a modern website quickly."
    requirements = [{
        "text": request,
        "status": "Confirmed",
        "source_quote": request,
        "verification_status": "quote_found",
        "reason": "",
    }]

    result = apply_vague_terms_to_requirements(
        requirements,
        detect_vague_terms(request),
    )

    confirmed = [item for item in result if item["status"] == "Confirmed"]
    unclear = [item for item in result if item["status"] == "Unclear"]
    assert len(confirmed) == 1
    assert confirmed[0]["text"] == "Build a website"
    assert confirmed[0]["source_quote"] == "website"
    assert confirmed[0]["source_quote"] in request
    assert {item["source_quote"] for item in unclear} == {"modern", "quickly"}


def test_subjective_design_modifiers_do_not_downgrade_explicit_website_requirement():
    request = "Create a website with a simple, premium design."
    requirements = [{
        "text": request,
        "status": "Confirmed",
        "source_quote": request,
        "verification_status": "quote_found",
        "reason": "",
    }]

    result = apply_vague_terms_to_requirements(
        requirements,
        detect_vague_terms(request),
    )

    confirmed = [item for item in result if item["status"] == "Confirmed"]
    unclear = [item for item in result if item["status"] == "Unclear"]

    assert len(confirmed) == 1
    assert confirmed[0]["text"] == "Create a website"
    assert confirmed[0]["source_quote"] == "Create a website"
    assert confirmed[0]["source_quote"] in request
    assert {item["source_quote"] for item in unclear} == {"simple", "premium"}
    assert all(item["verification_status"] == "quote_found" for item in unclear)


def test_compound_design_phrase_is_split_into_individually_explained_vague_terms():
    requirements = [{
        "text": "simple, premium design",
        "status": "Unclear",
        "source_quote": "simple, premium design",
        "verification_status": "quote_found",
        "reason": "The intended premium design direction is subjective and needs concrete examples or criteria.",
    }]

    result = apply_vague_terms_to_requirements(
        requirements,
        detect_vague_terms("Create a website with a simple, premium design."),
    )

    unclear = {
        item["source_quote"]: item
        for item in result
        if item["status"] == "Unclear"
    }
    assert set(unclear) == {"simple", "premium"}
    assert "simplicity" in unclear["simple"]["reason"]
    assert "subjective" in unclear["premium"]["reason"]
    assert all(item["verification_status"] == "quote_found" for item in unclear.values())


def test_bakery_compound_request_keeps_explicit_scope_and_flags_vague_modifiers():
    request = "Need a website for my bakery, modern look, online orders, by next month."
    requirements = [
        {
            "text": "Need a website for my bakery",
            "status": "Unclear",
            "source_quote": request,
            "verification_status": "quote_found",
            "reason": "This is a relative deadline; an exact calendar date is required.",
        },
        {
            "text": "modern look",
            "status": "Confirmed",
            "source_quote": request,
            "verification_status": "quote_found",
            "reason": "",
        },
        {
            "text": "online orders",
            "status": "Confirmed",
            "source_quote": request,
            "verification_status": "quote_found",
            "reason": "",
        },
        {
            "text": "by next month",
            "status": "Confirmed",
            "source_quote": request,
            "verification_status": "quote_found",
            "reason": "",
        },
    ]

    result = apply_vague_terms_to_requirements(
        requirements,
        detect_vague_terms(request),
    )

    confirmed_texts = {
        item["text"] for item in result if item["status"] == "Confirmed"
    }
    unclear_texts = {
        item["text"] for item in result if item["status"] == "Unclear"
    }

    assert "Need a website for my bakery" in confirmed_texts
    assert "online orders" in confirmed_texts
    assert "modern look" in unclear_texts
    assert "by next month" in unclear_texts

    for item in result:
        assert item["source_quote"] in request
        assert item["verification_status"] == "quote_found"

