import pytest
from pydantic import ValidationError

from app.routes import briefs
from app.schemas.brief import BriefRequest


@pytest.mark.parametrize("value", ["", " ", "\n\t", "  \n   "])
def test_empty_and_whitespace_requests_are_rejected_before_analysis(value, monkeypatch):
    called = False

    def unexpected_provider_call(_):
        nonlocal called
        called = True
        raise AssertionError("provider must not be called for empty input")

    monkeypatch.setattr(briefs, "analyze_with_ai", unexpected_provider_call)
    with pytest.raises(ValidationError):
        request = BriefRequest(original_request=value)
        briefs.analyze_brief(request)
    assert called is False


def test_request_is_trimmed_before_analysis_and_echoed_consistently(monkeypatch):
    captured = {}

    def fake_analysis(value):
        captured["request"] = value
        return {
            "original_request": "provider supplied value",
            "project_type": "website",
            "requirements": [],
            "missing_fields": [],
            "critical_blockers": [],
            "deliverables": [],
            "client_questions": [],
            "project_details": {},
            "brief": {},
        }

    monkeypatch.setattr(briefs, "analyze_with_ai", fake_analysis)
    result = briefs.analyze_brief(BriefRequest(original_request="  Build a bakery website.  "))
    assert captured["request"] == "Build a bakery website."
    assert result["original_request"] == "Build a bakery website."


@pytest.mark.parametrize("value", ["123456789", "x" * 10001])
def test_request_length_limits_are_enforced(value):
    with pytest.raises(ValidationError):
        BriefRequest(original_request=value)


def test_request_accepts_exact_maximum_length():
    request = BriefRequest(original_request="x" * 10000)
    assert len(request.original_request) == 10000
