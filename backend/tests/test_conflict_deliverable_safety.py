from app.services.ai_service import sanitize_deliverable_descriptions


def test_payment_conflict_makes_deliverable_neutral():
    deliverables = [{"item": "Restaurant Website", "desc": "A website for the restaurant that does not accept online payments."}]
    result = sanitize_deliverable_descriptions(deliverables, [], [{"field": "Payment method"}])
    assert result[0]["item"] == "Restaurant Website"
    assert "Payment method policy/scope to be confirmed" in result[0]["desc"]
    assert "does not accept online payments" not in result[0]["desc"]


def test_table_booking_conflict_makes_deliverable_neutral():
    deliverables = [{"item": "Restaurant Website", "desc": "Website with no table booking functionality."}]
    result = sanitize_deliverable_descriptions(deliverables, [], [{"field": "Table booking"}])
    assert "Table booking policy/scope to be confirmed" in result[0]["desc"]
    assert "no table booking functionality" not in result[0]["desc"]


def test_non_conflicting_deliverable_is_unchanged():
    deliverables = [{"item": "Restaurant Website", "desc": "A website with restaurant hours and contact details."}]
    result = sanitize_deliverable_descriptions(deliverables, [], [{"field": "Payment method"}])
    assert result[0]["desc"] == "A website with restaurant hours and contact details."



def test_generic_functionality_promise_is_neutralized_without_requested_features():
    deliverables = [{"item": "Website", "desc": "A fully functional website for the business."}]
    result = sanitize_deliverable_descriptions(deliverables, [], [])
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    _, result = sanitize_unsupported_generic_website_inferences(
        {}, result, "Build a website for our business."
    )
    assert result[0]["desc"] == "Website deliverable; functionality and detailed scope to be confirmed."


def test_explicit_website_capabilities_are_preserved_but_generic_functionality_is_neutralized():
    deliverables = [{
        "item": "Website with gallery and contact form",
        "desc": "A functional website with a gallery and contact form.",
    }]
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    _, result = sanitize_unsupported_generic_website_inferences(
        {}, deliverables, "Build a website with a gallery and contact form."
    )
    assert result[0]["desc"] == (
        "Website deliverable; functionality and detailed scope to be confirmed."
    )
    assert "gallery" in result[0]["item"]
    assert "contact form" in result[0]["item"]



def test_generic_functionality_promise_is_neutralized_even_with_explicit_features():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    deliverables = [{
        "item": "5-page website with blog and contact form",
        "desc": "A fully functional website consisting of 5 pages, including a blog section and a contact form.",
    }]
    _, result = sanitize_unsupported_generic_website_inferences(
        {}, deliverables, "Build a 5-page website with a blog and contact form by 15 December."
    )
    assert result[0]["desc"] == "Website deliverable; functionality and detailed scope to be confirmed."
    assert "blog" in result[0]["item"]
    assert "contact form" in result[0]["item"]


def test_table_booking_description_does_not_assume_integrated_reservation_workflow():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    deliverables = [{
        "item": "Table booking system",
        "desc": "An integrated table booking functionality allowing customers to reserve tables online.",
    }]
    _, result = sanitize_unsupported_generic_website_inferences(
        {}, deliverables, "Build a website for our restaurant with table booking."
    )
    assert result[0]["desc"] == (
        "Table-booking functionality requested; booking workflow and implementation details to be confirmed."
    )


def test_restaurant_website_with_fully_functional_table_booking_gets_booking_specific_description():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    deliverables = [{
        "item": "Restaurant Website",
        "desc": "A fully functional website for the restaurant including table booking functionality.",
    }]
    _, result = sanitize_unsupported_generic_website_inferences(
        {}, deliverables, "Build a website for our restaurant with table booking."
    )
    assert result[0]["desc"] == (
        "Table-booking functionality requested; booking workflow and implementation details to be confirmed."
    )


def test_inferred_table_booking_is_not_treated_as_explicit_client_scope():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    deliverables = [{
        "item": "Restaurant Website",
        "desc": "A fully functional website for the restaurant including table booking functionality.",
    }]
    _, result = sanitize_unsupported_generic_website_inferences(
        {}, deliverables, "Build a website for our restaurant."
    )
    assert result[0]["desc"] == (
        "Website deliverable; functionality and detailed scope to be confirmed."
    )


def test_online_ordering_description_does_not_assume_integrated_workflow():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    deliverables = [{
        "item": "Online Ordering System",
        "desc": "An integrated online ordering feature on the website.",
    }]
    _, result = sanitize_unsupported_generic_website_inferences(
        {}, deliverables, "Need a website for my bakery, modern look, online orders, by next month."
    )
    assert result[0]["item"] == "Online Ordering System"
    assert result[0]["desc"] == (
        "Online ordering functionality requested; ordering workflow and implementation details to be confirmed."
    )


def test_restaurant_website_with_table_booking_has_neutral_booking_description():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    deliverables = [{
        "item": "Restaurant website with table booking",
        "desc": "A fully functional website for the restaurant including table booking functionality.",
    }]

    _, result = sanitize_unsupported_generic_website_inferences(
        {},
        deliverables,
        "Build a website for our restaurant with table booking.",
    )

    assert result[0]["desc"] == (
        "Table-booking functionality requested; booking workflow and implementation details to be confirmed."
    )


def test_online_ordering_remains_specific_when_generic_functional_website_phrase_is_present():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    deliverables = [{
        "item": "Online Ordering System",
        "desc": "A fully functional website with integrated online ordering.",
    }]

    _, result = sanitize_unsupported_generic_website_inferences(
        {},
        deliverables,
        "Build a website for my bakery with online orders.",
    )

    assert result[0]["desc"] == (
        "Online ordering functionality requested; ordering workflow and implementation details to be confirmed."
    )
