from app.services.brief_normalization import (
    confirm_explicit_broad_website_request,
    ensure_project_overview,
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
