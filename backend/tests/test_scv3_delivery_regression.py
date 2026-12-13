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


def test_online_ordering_must_not_be_included_is_detected():
    result = detect_scope_conflicts(
        "Include online ordering. Online ordering must not be included."
    )

    ordering = next(item for item in result if item["field"] == "Online ordering")
    assert ordering["positive_quote"] == "Include online ordering"
    assert ordering["negative_quote"] == "Online ordering must not be included"


def test_account_login_and_public_account_access_are_detected():
    result = detect_scope_conflicts(
        "Users must log in to view their account. "
        "The account area must also be accessible without user login."
    )

    authentication = next(item for item in result if item["field"] == "Authentication")
    assert authentication["positive_quote"] == "Users must log in to view their account"
    assert authentication["negative_quote"] == (
        "The account area must also be accessible without user login"
    )



def test_explicit_in_scope_and_out_of_scope_phrasing_is_detected():
    result = detect_scope_conflicts(
        "Delivery is in scope. Delivery is out of scope for launch."
    )

    delivery = next(item for item in result if item["field"] == "Delivery")
    assert delivery["positive_quote"] == "Delivery is in scope"
    assert delivery["negative_quote"] == "Delivery is out of scope for launch"


def test_not_part_of_scope_phrase_is_detected_without_positive_scope_claim():
    result = detect_scope_conflicts(
        "Include online ordering. Online ordering is not part of the project scope."
    )

    ordering = next(item for item in result if item["field"] == "Online ordering")
    assert ordering["positive_quote"] == "Include online ordering"
    assert ordering["negative_quote"] == (
        "Online ordering is not part of the project scope"
    )


def test_out_of_scope_without_positive_instruction_is_not_a_conflict():
    result = detect_scope_conflicts(
        "Pickup is out of scope for the first release."
    )

    assert not any(item["field"] == "Pickup" for item in result)



def test_not_part_of_scope_alone_is_not_misread_as_a_positive_instruction():
    result = detect_scope_conflicts(
        "Online ordering is not part of the project scope."
    )

    assert not any(item["field"] == "Online ordering" for item in result)



def test_project_scope_exclusion_wording_is_detected():
    result = detect_scope_conflicts(
        "Delivery is part of the project scope. "
        "Delivery is excluded from the project scope."
    )

    delivery = next(item for item in result if item["field"] == "Delivery")
    assert delivery["positive_quote"] == "Delivery is part of the project scope"
    assert delivery["negative_quote"] == "Delivery is excluded from the project scope"
