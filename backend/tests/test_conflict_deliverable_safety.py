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


def test_explicit_website_capabilities_do_not_trigger_generic_functionality_cleanup():
    deliverables = [{"item": "Website", "desc": "A functional website with a gallery and contact form."}]
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    _, result = sanitize_unsupported_generic_website_inferences(
        {}, deliverables, "Build a website with a gallery and contact form."
    )
    assert "functional website" in result[0]["desc"]
