from app.rules.contradiction_detection import detect_payment_policy_conflict


def test_detects_opposing_online_payment_instructions():
    request = (
        "The bakery website must accept online payments. "
        "Do not enable online payments at launch."
    )
    result = detect_payment_policy_conflict(request)

    assert result is not None
    assert result["field"] == "Payment method"
    assert "accept online payments" in result["positive_quote"].lower()
    assert "do not enable online payments" in result["negative_quote"].lower()
    assert "confirm" in result["question"].lower()


def test_detects_realistic_card_payment_launch_conflict():
    request = (
        "We need an ecommerce website for our clothing store. "
        "Customers must be able to pay online using cards. "
        "However, we do not want online payments enabled at launch. "
        "The website should support delivery and pickup. "
        "We need it completed by 15 January 2027. The budget is ₹80,000."
    )
    result = detect_payment_policy_conflict(request)

    assert result is not None
    assert result["field"] == "Payment method"
    assert result["positive_quote"] == "Customers must be able to pay online using cards."
    assert result["negative_quote"] == (
        "However, we do not want online payments enabled at launch."
    )
    assert "remain disabled" in result["question"]


def test_detects_conflict_when_negative_instruction_comes_first():
    request = (
        "Do not enable online payments at launch. "
        "Customers must be able to pay online using cards."
    )
    result = detect_payment_policy_conflict(request)

    assert result is not None
    assert result["positive_quote"].startswith("Customers must")
    assert result["negative_quote"].startswith("Do not enable")


def test_does_not_flag_a_single_payment_policy():
    assert detect_payment_policy_conflict(
        "The website should accept online payments."
    ) is None
    assert detect_payment_policy_conflict(
        "Do not enable online payments at launch."
    ) is None
    assert detect_payment_policy_conflict(
        "Customers must be able to pay online using cards."
    ) is None


def test_preserves_both_exact_source_sentences():
    request = (
        "We need an ecommerce website. Customers must be able to pay online using cards. "
        "However, we do not want online payments enabled at launch."
    )
    result = detect_payment_policy_conflict(request)

    assert result is not None
    assert result["positive_quote"] in request
    assert result["negative_quote"] in request
