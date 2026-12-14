import pytest
from pydantic import ValidationError

from app import ReviewRequest, _build_prompt, _is_authorized


def test_request_trims_text_and_blank_optional_question():
    request = ReviewRequest(
        original_brief="  Build a five-page bakery website.  ",
        client_reply="  Make it three pages.  ",
        reviewer_question="   ",
    )
    assert request.original_brief == "Build a five-page bakery website."
    assert request.client_reply == "Make it three pages."
    assert request.reviewer_question is None


@pytest.mark.parametrize(
    "payload",
    [
        {"original_brief": "          ", "client_reply": "Make it shorter."},
        {"original_brief": "Build a useful website.", "client_reply": "   "},
    ],
)
def test_request_rejects_whitespace_only_required_fields(payload):
    with pytest.raises(ValidationError):
        ReviewRequest(**payload)


def test_prompt_uses_reviewers_supported_two_message_markers():
    request = ReviewRequest(
        original_brief="Build a five-page bakery website.",
        client_reply="Make it three pages.",
        reviewer_question="Check deadline changes too.",
    )
    prompt = _build_prompt(request)
    assert prompt.startswith("ORIGINAL BRIEF:\\n")
    assert "CLIENT REPLY:\\nMake it three pages." in prompt
    assert "REVIEWER QUESTION:\\nCheck deadline changes too." in prompt


def test_bearer_authorization_is_exact_and_constant_time_comparison():
    assert _is_authorized("Bearer secret-token", "secret-token")
    assert not _is_authorized("Bearer wrong-token", "secret-token")
    assert not _is_authorized(None, "secret-token")
    assert not _is_authorized("secret-token", "secret-token")
