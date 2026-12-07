import pytest
from fastapi import HTTPException
from google.genai import errors

from app.routes import briefs
from app.schemas.brief import BriefRequest


def provider_error(status_code):
    error_type = errors.ServerError if status_code >= 500 else errors.ClientError
    return error_type(
        status_code,
        {
            "error": {
                "code": status_code,
                "message": "temporary provider failure",
                "status": "UNAVAILABLE" if status_code >= 500 else "RESOURCE_EXHAUSTED",
            }
        },
        None,
    )


@pytest.mark.parametrize("status_code", [408, 429, 500, 502, 503, 504])
def test_transient_provider_errors_return_retryable_503(monkeypatch, status_code):
    def fail_analysis(_):
        raise provider_error(status_code)

    monkeypatch.setattr(briefs, "analyze_with_ai", fail_analysis)

    with pytest.raises(HTTPException) as exc_info:
        briefs.analyze_brief(
            BriefRequest(original_request="Build a website for a bakery.")
        )

    assert exc_info.value.status_code == 503
    assert exc_info.value.headers["Retry-After"] == "30"
    assert "temporarily unavailable" in exc_info.value.detail
    assert "input box" in exc_info.value.detail


def test_unexpected_analysis_errors_keep_generic_502(monkeypatch):
    def fail_analysis(_):
        raise RuntimeError("internal detail should not reach the client")

    monkeypatch.setattr(briefs, "analyze_with_ai", fail_analysis)

    with pytest.raises(HTTPException) as exc_info:
        briefs.analyze_brief(
            BriefRequest(original_request="Build a website for a bakery.")
        )

    assert exc_info.value.status_code == 502
    assert "internal detail" not in exc_info.value.detail
