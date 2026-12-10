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
