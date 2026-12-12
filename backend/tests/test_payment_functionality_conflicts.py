from app.rules.contradiction_detection import detect_payment_policy_conflict


def test_payment_functionality_include_exclude_wording_is_detected():
    text = (
        "Build a website for an online bookstore. "
        "The website must include online payment functionality so customers can pay for their orders. "
        "Online payment functionality must not be included in the website. "
        "Customers should be able to browse books and view book details."
    )

    conflict = detect_payment_policy_conflict(text)

    assert conflict is not None
    assert conflict["field"] == "Payment method"
    assert conflict["positive_quote"] == (
        "The website must include online payment functionality so customers can pay for their orders."
    )
    assert conflict["negative_quote"] == (
        "Online payment functionality must not be included in the website."
    )
    assert conflict["positive_quote"] in text
    assert conflict["negative_quote"] in text


def test_payment_conflict_detector_does_not_flag_positive_only_functionality():
    text = (
        "Build a website for an online bookstore. "
        "The website must include online payment functionality so customers can pay for their orders."
    )
    assert detect_payment_policy_conflict(text) is None


def test_payment_conflict_detector_does_not_flag_negative_only_functionality():
    text = (
        "Build a website for an online bookstore. "
        "Online payment functionality must not be included in the website."
    )
    assert detect_payment_policy_conflict(text) is None

def test_payment_conflict_detector_does_not_flag_negated_include_wording():
    requests = [
        "Build a website. Do not include online payments.",
        "Build a website. The website must not include online payments.",
    ]
    for text in requests:
        assert detect_payment_policy_conflict(text) is None

