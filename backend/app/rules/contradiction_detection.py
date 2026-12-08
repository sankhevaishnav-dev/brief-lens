import re


_PAYMENT_POSITIVE = re.compile(
    r"[^.!?]*(?:wants?\s+(?:customers?\s+)?to\s+pay\s+online|"
    r"online payments?\s+(?:must|should|need to)\s+be\s+enabled|"
    r"accept\s+online payments?|enable\s+online payments?)[^.!?]*[.!?]?",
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



def detect_followup_conflicts(original_text: str, followup_text: str) -> list[dict]:
    """Detect supported payment-policy and explicit-deadline conflicts across messages."""
    from app.rules.vague_terms import has_conflicting_deadlines

    original = str(original_text or "")
    followup = str(followup_text or "")
    conflicts = []

    positive_original = _PAYMENT_POSITIVE.search(original)
    negative_original = _PAYMENT_NEGATIVE.search(original)
    positive_followup = _PAYMENT_POSITIVE.search(followup)
    negative_followup = _PAYMENT_NEGATIVE.search(followup)
    opposing_payment_evidence = (
        (positive_original and negative_followup)
        or (negative_original and positive_followup)
    )
    if opposing_payment_evidence:
        original_evidence = (
            positive_original.group(0).strip()
            if positive_original else negative_original.group(0).strip()
        )
        followup_evidence = (
            positive_followup.group(0).strip()
            if positive_followup else negative_followup.group(0).strip()
        )
        conflicts.append({
            "type": "payment_policy",
            "field": "Payment method",
            "original_evidence": original_evidence,
            "followup_evidence": followup_evidence,
            "reason": (
                "The client follow-up gives an opposing instruction about online payments. "
                "Keep the payment decision unresolved until one policy is confirmed."
            ),
            "question": (
                "Should customers be able to pay online at launch, or should online "
                "payments remain disabled? Please confirm one agreed payment policy."
            ),
        })

    if has_conflicting_deadlines(original + "\n" + followup):
        date_pattern = re.compile(
            r"\b(?:by|before|no later than|deadline(?: is)?(?: now)?|launch(?: by| on)?)\s+"
            r"(\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+\s+\d{4}|"
            r"[A-Za-z]+\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}|"
            r"\d{4}-\d{2}-\d{2})",
            re.IGNORECASE,
        )
        original_dates = [match.group(1) for match in date_pattern.finditer(original)]
        followup_dates = [match.group(1) for match in date_pattern.finditer(followup)]
        if original_dates and followup_dates and set(map(str.casefold, original_dates)) != set(map(str.casefold, followup_dates)):
            conflicts.append({
                "type": "deadline",
                "field": "Project deadline",
                "original_evidence": "; ".join(original_dates),
                "followup_evidence": "; ".join(followup_dates),
                "reason": "The client follow-up gives a different explicit deadline from the original request.",
                "question": "Which project deadline should be treated as the agreed date?",
            })

    return conflicts
