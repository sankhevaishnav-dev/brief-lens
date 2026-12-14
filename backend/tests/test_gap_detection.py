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


def test_design_preferences_are_missing_for_any_website_request():
    checklist = {"fields": [
        {"field": "design_preferences", "label": "Design preferences", "critical": False},
    ]}
    expected = [{
        "field": "design_preferences",
        "label": "Design preferences",
        "critical": False,
        "status": "TBC",
    }]
    assert detect_missing_fields({}, checklist, "I need a simple and premium-looking portfolio website") == expected
    assert detect_missing_fields({}, checklist, "Build a portfolio website") == expected
    assert detect_missing_fields({}, checklist, "Build a website for our business") == expected


def test_design_preferences_do_not_apply_to_non_website_requests():
    checklist = {"fields": [
        {"field": "design_preferences", "label": "Design preferences", "critical": False},
    ]}
    assert detect_missing_fields({}, checklist, "Build a mobile banking app") == []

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


def test_fitness_class_fields_only_apply_to_class_booking_requests():
    checklist = {"fields": [
        {"field": "class_capacity", "label": "Fitness class capacity", "critical": False},
        {"field": "booking_cancellation", "label": "Booking and cancellation rules", "critical": False},
        {"field": "notification_channels", "label": "Booking notification channels", "critical": False},
    ]}
    assert detect_missing_fields({}, checklist, "Build a generic mobile banking app") == []
    result = detect_missing_fields(
        {}, checklist,
        "Build an Android app for booking fitness classes",
    )
    assert {item["field"] for item in result} == {
        "class_capacity", "booking_cancellation", "notification_channels"
    }


def test_inventory_fields_only_apply_to_inventory_software():
    checklist = {"fields": [
        {"field": "inventory_units", "label": "Inventory units", "critical": False},
        {"field": "low_stock_thresholds", "label": "Low-stock thresholds", "critical": False},
        {"field": "stock_adjustments", "label": "Stock adjustments", "critical": False},
        {"field": "inventory_audit_history", "label": "Inventory audit history", "critical": False},
        {"field": "inventory_reports", "label": "Inventory reports", "critical": False},
    ]}
    assert detect_missing_fields({}, checklist, "Build a generic CRM system") == []
    result = detect_missing_fields(
        {}, checklist,
        "Build an inventory management system for a small warehouse",
    )
    assert {item["field"] for item in result} == {
        "inventory_units", "low_stock_thresholds", "stock_adjustments",
        "inventory_audit_history", "inventory_reports"
    }



def test_explicit_inventory_management_purpose_is_not_reported_missing():
    checklist = {"fields": [
        {"field": "software_purpose", "label": "Purpose of the software", "critical": True},
        {"field": "platform", "label": "Target platform or environment", "critical": True},
    ]}
    result = detect_missing_fields(
        {"software_purpose": ""},
        checklist,
        "Build an inventory management system for a small warehouse.",
    )
    assert [item["field"] for item in result] == ["platform"]


def test_software_purpose_remains_missing_when_request_is_generic():
    checklist = {"fields": [
        {"field": "software_purpose", "label": "Purpose of the software", "critical": True},
    ]}
    result = detect_missing_fields(
        {"software_purpose": ""},
        checklist,
        "Build a software system.",
    )
    assert [item["field"] for item in result] == ["software_purpose"]


def test_inventory_reports_remain_missing_without_format_and_frequency():
    checklist = {"fields": [
        {"field": "inventory_reports", "label": "Inventory report formats and frequency"},
    ]}
    result = detect_missing_fields(
        {"inventory_reports": "Generate low-stock reports"},
        checklist,
        "Build an inventory system that generates low-stock reports.",
    )
    assert [item["field"] for item in result] == ["inventory_reports"]


def test_inventory_reports_are_resolved_when_format_and_frequency_are_explicit():
    checklist = {"fields": [
        {"field": "inventory_reports", "label": "Inventory report formats and frequency"},
    ]}
    result = detect_missing_fields(
        {"inventory_reports": "Daily PDF reports"},
        checklist,
        "Generate daily PDF low-stock reports.",
    )
    assert result == []



def test_online_orders_remain_missing_when_ai_guesses_payment_and_fulfilment():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
    ]}
    result = detect_missing_fields(
        {"payment_method": "Online payment", "delivery_pickup": "Home delivery"},
        checklist,
        "Need a website for my bakery with online orders.",
    )
    assert {item["field"] for item in result} == {"payment_method", "delivery_pickup"}


def test_explicit_payment_and_fulfilment_close_ordering_gaps():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
    ]}
    result = detect_missing_fields(
        {"payment_method": "Cash on delivery", "delivery_pickup": "Home delivery and pickup"},
        checklist,
        "Need a bakery website with online orders, cash on delivery, and pickup.",
    )
    assert result == []


def test_no_online_ordering_does_not_create_payment_or_fulfilment_gaps():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
    ]}
    result = detect_missing_fields(
        {"payment_method": "TBC", "delivery_pickup": "TBC"},
        checklist,
        "Build a website. Do not include online ordering.",
    )
    assert result == []


def test_payment_method_mentioned_as_undecided_does_not_close_payment_gap():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
    ]}
    result = detect_missing_fields(
        {"payment_method": "To be decided"},
        checklist,
        "Build a bakery website with online orders. The payment method is to be decided.",
    )
    assert [item["field"] for item in result] == ["payment_method"]

def test_explicit_but_undecided_payment_and_fulfilment_remain_gaps():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
    ]}
    result = detect_missing_fields(
        {"payment_method": "Cash on delivery", "delivery_pickup": "Home delivery"},
        checklist,
        "Need a bakery website with online orders. Cash on delivery is still to be decided, "
        "and delivery is pending confirmation.",
    )
    assert {item["field"] for item in result} == {"payment_method", "delivery_pickup"}



def test_explicit_ecommerce_feature_list_closes_required_features_gap():
    checklist = {"fields": [
        {"field": "features", "label": "Required website features", "critical": True},
    ]}
    request = (
        "Build an e-commerce website with homepage, product listing pages, "
        "product detail pages, shopping cart, wishlist, product search, "
        "product reviews, order tracking and admin dashboard."
    )
    assert detect_missing_fields({"features": ""}, checklist, request) == []


def test_explicit_business_content_provision_closes_content_owner_gap():
    checklist = {"fields": [
        {"field": "content_owner", "label": "Who provides website content", "critical": False},
    ]}
    request = "The business will provide product images, descriptions and branding materials."
    assert detect_missing_fields({"content_owner": ""}, checklist, request) == []


def test_content_owner_remains_missing_when_source_does_not_assign_responsibility():
    checklist = {"fields": [
        {"field": "content_owner", "label": "Who provides website content", "critical": False},
    ]}
    assert detect_missing_fields({"content_owner": ""}, checklist, "Build a clothing website.")



def test_explicit_credit_debit_and_upi_payment_methods_close_payment_gap():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
    ]}
    request = (
        "Build an e-commerce website. Customers can pay using credit cards, "
        "debit cards and UPI."
    )
    assert detect_missing_fields({"payment_method": ""}, checklist, request) == []


def test_explicit_completion_definition_closes_acceptance_gap():
    checklist = {"fields": [
        {"field": "acceptance_criteria", "label": "Definition of project completion", "critical": True},
    ]}
    request = (
        "The project will be considered complete when all agreed features are "
        "implemented, tested and approved by the business owner."
    )
    assert detect_missing_fields({"acceptance_criteria": ""}, checklist, request) == []


def test_explicit_table_booking_closes_general_features_gap():
    checklist = {"fields": [
        {"field": "features", "label": "Required website features", "critical": True},
        {"field": "booking_details", "label": "Table booking details", "critical": True},
    ]}
    request = "Build a website for our restaurant with table booking."
    result = detect_missing_fields(
        {"features": "", "booking_details": ""},
        checklist,
        request,
    )
    assert [item["field"] for item in result] == ["booking_details"]


def test_explicit_table_booking_details_remain_missing_without_booking_rules():
    checklist = {"fields": [
        {"field": "features", "label": "Required website features", "critical": True},
        {"field": "booking_details", "label": "Table booking details", "critical": True},
    ]}
    request = "Build a website for our restaurant with table booking."
    result = detect_missing_fields(
        {"features": "", "booking_details": ""},
        checklist,
        request,
    )
    assert result == [{
        "field": "booking_details",
        "label": "Table booking details",
        "critical": True,
        "status": "TBC",
    }]


def test_ai_guess_of_table_booking_does_not_resolve_booking_rules():
    checklist = {"fields": [
        {"field": "booking_details", "label": "Table booking details", "critical": True},
    ]}
    result = detect_missing_fields(
        {"booking_details": "table booking"},
        checklist,
        "Build a website for our restaurant with table booking.",
    )
    assert [item["field"] for item in result] == ["booking_details"]


def test_explicit_table_booking_capacity_availability_and_rules_resolve_gap():
    checklist = {"fields": [
        {"field": "booking_details", "label": "Table booking details", "critical": True},
    ]}
    request = (
        "Build a restaurant website with table booking for parties of 2 to 6, "
        "available dates and time slots, booking confirmation emails, and "
        "cancellation rules."
    )
    result = detect_missing_fields(
        {"booking_details": "parties of 2 to 6; dates and time slots; confirmation and cancellation rules"},
        checklist,
        request,
    )
    assert result == []


def test_appointment_booking_cancellation_gap_applies_to_appointment_apps():
    checklist = {"fields": [
        {"field": "booking_cancellation", "label": "Booking and cancellation rules", "critical": False},
        {"field": "class_capacity", "label": "Fitness class capacity", "critical": False},
        {"field": "class_schedule_details", "label": "Class schedule", "critical": False},
        {"field": "notification_channels", "label": "Booking notification channels", "critical": False},
    ]}
    request = (
        "Build a mobile application for booking appointments. "
        "The application must allow users to cancel appointments. "
        "Appointment cancellation must not be available to users."
    )
    result = detect_missing_fields({}, checklist, request)
    assert [item["field"] for item in result] == ["booking_cancellation"]


def test_appointment_cancellation_gap_does_not_enable_fitness_only_fields():
    checklist = {"fields": [
        {"field": "class_capacity", "label": "Fitness class capacity", "critical": False},
        {"field": "class_schedule_details", "label": "Class schedule", "critical": False},
        {"field": "notification_channels", "label": "Booking notification channels", "critical": False},
    ]}
    request = "Build a mobile application for booking appointments."
    assert detect_missing_fields({}, checklist, request) == []

def test_explicit_no_online_payment_resolves_payment_policy_gap():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
    ]}
    request = "Build a website with no online payment functionality."
    assert detect_missing_fields({"payment_method": ""}, checklist, request) == []


def test_payment_exclusion_does_not_hide_required_payment_in_later_clause():
    checklist = {"fields": [
        {"field": "payment_method", "label": "Payment method", "critical": True},
    ]}
    request = "No online payments, but cash on delivery is required."
    assert detect_missing_fields({"payment_method": ""}, checklist, request) == []

