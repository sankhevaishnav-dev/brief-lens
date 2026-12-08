from app.validator.quote_verifier import verify_requirement_quotes


def test_valid_exact_quote_is_verified():
    original = "Build a bakery website with online ordering."

    requirements = [{
        "text": "Online ordering",
        "status": "Confirmed",
        "source_quote": "online ordering"
    }]

    result = verify_requirement_quotes(original, requirements)

    assert result[0]["verification_status"] == "quote_found"
    assert result[0]["status"] == "Confirmed"


def test_invalid_quote_downgrades_confirmed():
    original = "Build a bakery website."

    requirements = [{
        "text": "Online payments",
        "status": "Confirmed",
        "source_quote": "online payments"
    }]

    result = verify_requirement_quotes(original, requirements)

    assert result[0]["verification_status"] == "quote_not_found"
    assert result[0]["status"] == "Unclear"


def test_empty_quote_is_rejected():
    original = "Build a bakery website."

    requirements = [{
        "text": "Online payments",
        "status": "Confirmed",
        "source_quote": ""
    }]

    result = verify_requirement_quotes(original, requirements)

    assert result[0]["verification_status"] == "quote_not_found"
    assert result[0]["status"] == "Unclear"


def test_unclear_requirement_quote_is_also_verified():
    original = "The website should have a modern look."

    requirements = [{
        "text": "Modern look",
        "status": "Unclear",
        "source_quote": "modern look"
    }]

    result = verify_requirement_quotes(original, requirements)

    assert result[0]["verification_status"] == "quote_found"
    assert result[0]["status"] == "Unclear"

def test_fabricated_source_quote_is_downgraded_to_unclear():
    original = "Build a three-page photography portfolio website."

    requirements = [{
        "text": "Online booking",
        "status": "Confirmed",
        "source_quote": "The website must include online booking."
    }]

    result = verify_requirement_quotes(original, requirements)

    assert result[0]["verification_status"] == "quote_not_found"
    assert result[0]["status"] == "Unclear"
    assert "could not be verified" in result[0]["reason"]
