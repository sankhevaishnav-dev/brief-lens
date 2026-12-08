import re


# Match complete sentences so the original wording can be retained as evidence.
_SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\\s+|\\n+")

_PAYMENT_POSITIVE = re.compile(
    r"(?:"
    r"\\b(?:accept|support|allow|enable|offer|process)\\s+(?:online\\s+)?payments?\\b|"
    r"\\bpay\\s+online\\b|"
    r"\\b(?:customers?|users?)\\s+(?:must|should|need to|have to|can)\\s+"
    r"(?:be able to\\s+)?pay\\s+online\\b|"
    r"\\bonline payments?\\s+(?:must|should|need to)\\s+be\\s+enabled\\b|"
    r"\\bonline payments?\\s+(?:will be|are to be)\\s+enabled\\b"
    r")",
    re.IGNORECASE,
)
_PAYMENT_NEGATIVE = re.compile(
    r"(?:"
    r"\\b(?:do not|don't|dont|must not|should not|cannot|can't)\\s+"
    r"(?:want\\s+)?(?:to\\s+)?(?:enable|accept|allow|support)\\s+"
    r"(?:online\\s+)?payments?\\b|"
    r"\\b(?:do not|don't|dont|must not|should not)\\s+want\\s+"
    r"(?:online\\s+)?payments?\\s+(?:to\\s+be\\s+)?enabled\\b|"
    r"\\b(?:keep|leave)\\s+(?:online\\s+)?payments?\\s+disabled\\b|"
    r"\\bno\\s+(?:online\\s+)?payments?\\b|"
    r"\\bonline payments?\\s+(?:must|should|need to)\\s+not\\s+be\\s+enabled\\b|"
    r"\\bonline payments?\\s+(?:are|is)\\s+not\\s+required\\b"
    r")",
    re.IGNORECASE,
)


def detect_payment_policy_conflict(original_text: str) -> dict | None:
    """Find explicit opposing online-payment instructions and preserve both sentences."""
    sentences = [
        sentence.strip()
        for sentence in _SENTENCE_BOUNDARY.split(original_text)
        if sentence.strip()
    ]

    positive_quote = next(
        (
            sentence for sentence in sentences
            if _PAYMENT_POSITIVE.search(sentence)
            and not _PAYMENT_NEGATIVE.search(sentence)
        ),
        None,
    )
    negative_quote = next(
        (sentence for sentence in sentences if _PAYMENT_NEGATIVE.search(sentence)),
        None,
    )

    if not positive_quote or not negative_quote:
        return None

    return {
        "field": "Payment method",
        "positive_quote": positive_quote,
        "negative_quote": negative_quote,
        "reason": (
            "The request contains opposing instructions about online payments. "
            "Confirm whether online payments should be enabled at launch."
        ),
        "blocker": "Conflicting online-payment instructions",
        "question": (
            "Should customers be able to pay online at launch, or should online "
            "payments remain disabled? Please confirm one agreed payment policy."
        ),
    }
