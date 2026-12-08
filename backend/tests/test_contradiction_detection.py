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


def test_does_not_flag_a_single_payment_policy():
    assert detect_payment_policy_conflict(
        "The website should accept online payments."
    ) is None
    assert detect_payment_policy_conflict(
        "Do not enable online payments at launch."
    ) is None
