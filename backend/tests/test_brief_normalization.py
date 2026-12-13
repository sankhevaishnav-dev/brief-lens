from app.services.brief_normalization import (
    confirm_explicit_broad_website_request,
    ensure_project_overview,
    filter_missing_fields_to_checklist,
)


def test_blank_overview_falls_back_to_exact_original_request():
    request = "Build a website for our restaurant with table booking."
    brief = {"project_overview": "", "scope": "", "objectives": ""}
    result = ensure_project_overview(brief, request)
    assert result["project_overview"] == request
    assert result["scope"] == ""
    assert result["objectives"] == ""


def test_whitespace_overview_falls_back_to_trimmed_request():
    result = ensure_project_overview({"project_overview": "  "}, "  Build a website.  ")
    assert result["project_overview"] == "Build a website."


def test_existing_model_overview_is_preserved():
    brief = {"project_overview": "A business website."}
    result = ensure_project_overview(brief, "Build a website for our business.")
    assert result["project_overview"] == "A business website."


def test_explicit_broad_website_request_is_confirmed():
    request = "Build a website for our business."
    requirements = [{
        "text": "Build a website", "status": "Unclear",
        "source_quote": request, "reason": "Vague request",
    }]
    result = confirm_explicit_broad_website_request(requirements, request)
    assert result[0]["status"] == "Confirmed"
    assert "scope remains unresolved" in result[0]["reason"]


def test_website_not_explicitly_requested_is_not_promoted():
    requirements = [{
        "text": "website", "status": "Unclear",
        "source_quote": "modern website", "reason": "unclear",
    }]
    result = confirm_explicit_broad_website_request(requirements, "A modern online presence.")
    assert result[0]["status"] == "Unclear"



def test_filters_brief_template_fields_out_of_client_missing_gaps():
    checklist = {
        "fields": [
            {"field": "page_count", "label": "Number of pages"},
            {"field": "features", "label": "Required website features"},
            {"field": "budget", "label": "Project budget"},
            {"field": "acceptance_criteria", "label": "Definition of project completion"},
        ]
    }
    missing = [
        {"field": "Number of pages", "value": "TBC", "priority": "high"},
        {"field": "project_overview", "value": "TBC", "priority": "high"},
        {"field": "objectives", "value": "TBC", "priority": "high"},
        {"field": "target_audience", "value": "TBC", "priority": "high"},
        {"field": "scope", "value": "TBC", "priority": "high"},
        {"field": "exclusions", "value": "TBC", "priority": "high"},
        {"field": "assumptions", "value": "TBC", "priority": "high"},
        {"field": "dependencies", "value": "TBC", "priority": "high"},
        {"field": "risks", "value": "TBC", "priority": "high"},
        {"field": "Project budget", "value": "TBC", "priority": "medium"},
    ]

    result = filter_missing_fields_to_checklist(missing, checklist)

    assert [item["field"] for item in result] == [
        "Number of pages", "Project budget"
    ]


def test_checklist_gap_filter_accepts_field_names_and_human_labels():
    checklist = {
        "fields": [
            {"field": "page_count", "label": "Number of pages"},
            {"field": "features", "label": "Required website features"},
        ]
    }
    missing = [
        {"field": "page_count", "value": "TBC", "priority": "high"},
        {"field": "Required website features", "value": "TBC", "priority": "high"},
        {"field": "unrelated_schema_property", "value": "TBC", "priority": "high"},
    ]

    result = filter_missing_fields_to_checklist(missing, checklist)

    assert [item["field"] for item in result] == [
        "page_count", "Required website features"
    ]

def test_model_feature_gap_is_removed_when_original_request_names_table_booking():
    checklist = {"fields": [
        {"field": "features", "label": "Required website features", "critical": True},
        {"field": "booking_details", "label": "Table booking details", "critical": True},
    ]}
    model_gaps = [
        {"field": "Required website features", "value": "TBC", "priority": "high"},
        {"field": "Table booking details", "value": "TBC", "priority": "high"},
    ]

    result = filter_missing_fields_to_checklist(
        model_gaps,
        checklist,
        "Build a website for our restaurant with table booking.",
    )

    assert [item["field"] for item in result] == ["Table booking details"]



def test_generic_business_website_inferences_are_cleared():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    brief = {
        "target_audience": "Customers of the small business",
        "objectives": "Provide an online presence for the small business",
        "scope": "Website development",
    }
    deliverables = [{"item": "Website", "desc": "A functional website for the small business"}]

    brief, deliverables = sanitize_unsupported_generic_website_inferences(
        brief, deliverables, "I need a website for my small business."
    )

    assert brief["target_audience"] == ""
    assert brief["objectives"] == ""
    assert brief["scope"] == "Website development"
    assert deliverables[0]["desc"] == "Website deliverable; functionality and detailed scope to be confirmed."


def test_explicit_audience_is_preserved():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    brief = {"target_audience": "Parents of school-age children", "objectives": ""}
    brief, _ = sanitize_unsupported_generic_website_inferences(
        brief, [], "Build a website for parents of school-age children."
    )
    assert brief["target_audience"] == "Parents of school-age children"



def test_subjective_visual_objective_is_cleared():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    brief = {"objectives": "Deliver a clean, premium website."}
    brief, _ = sanitize_unsupported_generic_website_inferences(
        brief, [], "Create a website with a simple, premium design."
    )
    assert brief["objectives"] == ""


def test_specific_business_objective_is_preserved():
    from app.services.brief_normalization import sanitize_unsupported_generic_website_inferences

    brief = {"objectives": "Increase online table bookings."}
    brief, _ = sanitize_unsupported_generic_website_inferences(
        brief, [], "Build a website for our restaurant with table booking to increase online reservations."
    )
    assert brief["objectives"] == "Increase online table bookings."
