from app.rules.contradiction_detection import detect_scope_conflicts


def test_delivery_excluded_from_launch_scope_is_detected_as_conflict():
    result = detect_scope_conflicts(
        "Provide delivery. Delivery must be excluded from launch scope."
    )

    delivery = next(item for item in result if item["field"] == "Delivery")
    assert delivery["positive_quote"] == "Provide delivery"
    assert delivery["negative_quote"] == "Delivery must be excluded from launch scope"


def test_excluded_delivery_without_positive_requirement_is_not_a_conflict():
    result = detect_scope_conflicts(
        "Delivery must be excluded from launch scope."
    )

    assert not any(item["field"] == "Delivery" for item in result)
