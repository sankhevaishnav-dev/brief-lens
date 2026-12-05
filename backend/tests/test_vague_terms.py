
from app.rules.vague_terms import detect_vague_terms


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