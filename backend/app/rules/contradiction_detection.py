import re


_PAYMENT_POSITIVE = re.compile(
    r"[^.!?]*(?:wants?\s+(?:customers?\s+)?to\s+pay\s+online|"
    r"online payments?\s+(?:must|should|need to)\s+be\s+enabled|"
    r"accept\s+online payments?|(?<!do not )enable\s+online payments?)[^.!?]*[.!?]?",
    re.IGNORECASE,
)
_PAYMENT_NEGATIVE = re.compile(
    r"[^.!?]*(?:online payments?\s+(?:must|should|need to)\s+not\s+be\s+enabled|"
    r"do\s+not\s+enable\s+online payments?|"
    r"no\s+online payments?|online payments?\s+(?:are|is)\s+not\s+required)[^.!?]*[.!?]?",
    re.IGNORECASE,
)


def detect_payment_policy_conflict(original_text: str) -> dict | None:
    """Find explicit opposing online-payment instructions and preserve both quotes."""
    positive = _PAYMENT_POSITIVE.search(original_text)
    negative = _PAYMENT_NEGATIVE.search(original_text)
    if not positive or not negative:
        return None

    positive_quote = positive.group(0).strip()
    negative_quote = negative.group(0).strip()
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
