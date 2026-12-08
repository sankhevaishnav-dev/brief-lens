from app.rules.exclusion_detection import is_explicitly_excluded


def test_excludes_feature_explicitly_declared_not_needed():
    assert is_explicitly_excluded("Online ordering", "We do not need online ordering.") is True


def test_does_not_apply_delivery_negation_to_ordering_after_but():
    request = "No delivery, but online ordering is required."
    assert is_explicitly_excluded("Delivery", request) is True
    assert is_explicitly_excluded("Online ordering", request) is False


def test_does_not_apply_ordering_negation_to_delivery_after_but():
    request = "No online ordering, but delivery is required."
    assert is_explicitly_excluded("Online ordering", request) is True
    assert is_explicitly_excluded("Delivery", request) is False


def test_detects_negation_after_feature():
    assert is_explicitly_excluded("Payment", "Online payments are not required.") is True


def test_unrelated_fields_are_not_marked_excluded():
    assert is_explicitly_excluded("Project deadline", "No delivery is needed.") is False


def test_explicitly_excluded_table_booking_is_not_requested_again():
    request = "Build a restaurant website, but no table booking is needed."
    assert is_explicitly_excluded("Table booking details", request) is True


def test_booking_exclusion_does_not_hide_online_ordering():
    request = "No table booking, but online ordering is required."
    assert is_explicitly_excluded("Table booking details", request) is True
    assert is_explicitly_excluded("Online ordering", request) is False
