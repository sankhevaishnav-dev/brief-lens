import pytest
from pydantic import ValidationError

from app.schemas.brief import BriefRequest


def test_trims_leading_and_trailing_whitespace():
    request = BriefRequest(original_request="  Build a bakery website  ")
    assert request.original_request == "Build a bakery website"


def test_rejects_request_shorter_than_ten_characters():
    with pytest.raises(ValidationError):
        BriefRequest(original_request="website")


def test_accepts_request_at_minimum_length():
    request = BriefRequest(original_request="1234567890")
    assert request.original_request == "1234567890"


def test_accepts_request_at_maximum_length():
    request = BriefRequest(original_request="x" * 10000)
    assert len(request.original_request) == 10000


def test_rejects_request_longer_than_maximum_length():
    with pytest.raises(ValidationError):
        BriefRequest(original_request="x" * 10001)


@pytest.mark.parametrize("value", [None, 123, [], {}])
def test_rejects_non_string_request_values(value):
    with pytest.raises(ValidationError):
        BriefRequest(original_request=value)


def test_rejects_whitespace_only_request_after_trimming():
    with pytest.raises(ValidationError):
        BriefRequest(original_request="          ")
