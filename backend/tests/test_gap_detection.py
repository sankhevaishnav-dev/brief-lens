from app.rules.gap_detection import detect_missing_fields


def test_detects_missing_fields():
    extracted_data = {"page_count": 5, "features": ["online ordering"]}
    checklist = {"fields": [
        {"field": "page_count", "label": "Number of pages", "critical": True},
        {"field": "features", "label": "Required features", "critical": True},
        {"field": "deadline", "label": "Project deadline", "critical": True},
    ]}
    result = detect_missing_fields(extracted_data, checklist)
    assert len(result) == 1
    assert result[0]["field"] == "deadline"
    assert result[0]["critical"] is True
    assert result[0]["status"] == "TBC"


def test_detects_empty_values():
    result = detect_missing_fields(
        {"page_count": "", "features": []},
        {"fields": [
            {"field": "page_count", "label": "Number of pages"},
            {"field": "features", "label": "Required features"},
        ]},
    )
    assert len(result) == 2


def test_detects_none_values():
    result = detect_missing_fields(
        {"page_count": None},
        {"fields": [{"field": "page_count", "label": "Number of pages"}]},
    )
    assert len(result) == 1
    assert result[0]["field"] == "page_count"


def test_detects_whitespace_values():
    result = detect_missing_fields(
        {"page_count": "   "},
        {"fields": [{"field": "page_count", "label": "Number of pages"}]},
    )
    assert len(result) == 1


def test_detects_empty_dictionaries():
    result = detect_missing_fields(
        {"features": {}},
        {"fields": [{"field": "features", "label": "Required features"}]},
    )
    assert len(result) == 1


def test_non_critical_missing_field():
    result = detect_missing_fields(
        {},
        {"fields": [{"field": "color_theme", "label": "Website color theme", "critical": False}]},
    )
    assert len(result) == 1
    assert result[0]["critical"] is False


def test_missing_field_contains_correct_label():
    result = detect_missing_fields(
        {},
        {"fields": [{"field": "deadline", "label": "Project deadline", "critical": True}]},
    )
    assert result[0]["label"] == "Project deadline"


def test_payment_and_delivery_are_conditional_for_generic_websites():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
        {"field": "page_count", "label": "Number of pages", "critical": True},
    ]}
    result = detect_missing_fields({}, checklist, "Build a portfolio website")
    assert [item["field"] for item in result] == ["page_count"]


def test_payment_and_delivery_apply_to_ecommerce():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
    ]}
    result = detect_missing_fields({}, checklist, "Build an e-commerce website")
    assert {item["field"] for item in result} == {"payment_method", "delivery_pickup"}


def test_booking_alone_does_not_trigger_payment_or_delivery():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
    ]}
    result = detect_missing_fields({}, checklist, "Build a restaurant website with table booking")
    assert result == []


def test_table_booking_details_are_conditional():
    checklist = {"fields": [
        {"field": "booking_details", "label": "Table booking details", "critical": True},
    ]}
    assert detect_missing_fields({}, checklist, "Build a restaurant website with table booking") == [
        {
            "field": "booking_details",
            "label": "Table booking details",
            "critical": True,
            "status": "TBC",
        }
    ]
    assert detect_missing_fields({}, checklist, "Build a restaurant website") == []


def test_design_preferences_are_conditional_on_vague_style_terms():
    checklist = {"fields": [
        {"field": "design_preferences", "label": "Design preferences", "critical": False},
    ]}
    assert detect_missing_fields({}, checklist, "I need a simple and premium-looking portfolio website") == [
        {
            "field": "design_preferences",
            "label": "Design preferences",
            "critical": False,
            "status": "TBC",
        }
    ]
    assert detect_missing_fields({}, checklist, "Build a portfolio website") == []


def test_excluding_online_ordering_suppresses_payment_and_delivery_gaps():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
        {"field": "page_count", "label": "Number of pages", "critical": True},
    ]}
    result = detect_missing_fields(
        {},
        checklist,
        "Build a 3-page business website. Do not include online ordering.",
    )
    assert [item["field"] for item in result] == ["page_count"]


def test_separately_requested_delivery_remains_applicable_when_ordering_excluded():
    checklist = {"fields": [
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
    ]}
    result = detect_missing_fields(
        {},
        checklist,
        "Do not include online ordering, but delivery is required.",
    )
    assert [item["field"] for item in result] == ["delivery_pickup"]

def test_online_orders_trigger_payment_and_delivery_gaps():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
    ]}
    result = detect_missing_fields({}, checklist, "Need a bakery website with online orders")
    assert {item["field"] for item in result} == {"payment_method", "delivery_pickup"}


def test_explicitly_excluding_online_orders_suppresses_payment_and_delivery_gaps():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
    ]}
    result = detect_missing_fields({}, checklist, "Build a website with no online orders")
    assert result == []
