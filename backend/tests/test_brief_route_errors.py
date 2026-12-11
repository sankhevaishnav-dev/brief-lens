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


def test_provider_diagnostics_are_bounded_and_do_not_log_request_or_credentials(monkeypatch, capsys):
    request_secret = "PRIVATE_REQUEST_SENTINEL"
    credential_secret = "PRIVATE_API_KEY_SENTINEL"
    printed = []
    monkeypatch.setattr("builtins.print", lambda *args: printed.append(" ".join(map(str, args))))

    def fail_analysis(_):
        raise errors.ServerError(
            503,
            {
                "error": {
                    "code": 503,
                    "message": "temporary provider failure api_key: PRIVATE_API_KEY_SENTINEL",
                    "status": "UNAVAILABLE",
                }
            },
            None,
        )

    monkeypatch.setattr(briefs, "analyze_with_ai", fail_analysis)

    with pytest.raises(HTTPException):
        briefs.analyze_brief(BriefRequest(original_request=f"Build a website. {request_secret}"))

    output = "\n".join(printed)
    assert "code=503" in output
    assert "status=UNAVAILABLE" in output
    assert "temporary provider failure" in output
    assert request_secret not in output
    assert credential_secret not in output
    assert "[redacted]" in output


def test_unexpected_exception_details_are_redacted_from_logs(monkeypatch, capsys):
    secret_detail = "SECRET_SENTINEL_DO_NOT_LOG"

    def fail_analysis(_):
        raise RuntimeError(secret_detail)

    monkeypatch.setattr(briefs, "analyze_with_ai", fail_analysis)

    with pytest.raises(HTTPException):
        briefs.analyze_brief(
            BriefRequest(original_request="Build a website for a bakery.")
        )

    output = capsys.readouterr().out
    assert "exception details redacted" in output
    assert secret_detail not in output
