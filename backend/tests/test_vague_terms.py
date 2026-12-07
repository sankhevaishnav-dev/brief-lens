from app.rules.vague_terms import (
    apply_vague_terms_to_requirements,
    detect_vague_terms,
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

    assert len(result) == 2
    assert result[0]["status"] == "Confirmed"
    assert result[1]["source_quote"] == "simple"
