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



_FEATURE_POLICIES = {
    "contact form": r"contact form",
    "blog": r"blog",
    "site search": r"(?:site search|search functionality|search feature)",
    "user login": r"(?:user login|user authentication|sign in|authentication)",
    "notifications": r"(?:email notifications|push notifications|notifications)",
    "booking": r"(?:table booking|restaurant booking|class booking|booking system|reservations)",
    "delivery": r"(?:delivery|shipping)",
    "pickup": r"(?:pickup|pick up)",
    "admin dashboard": r"(?:admin dashboard|admin panel)",
    "multiple languages": r"(?:multiple languages|multi language|multilingual)",
}


def _sentence_for_match(text: str, match: re.Match) -> str:
    start = max(text.rfind(".", 0, match.start()), text.rfind("!", 0, match.start()), text.rfind("?", 0, match.start())) + 1
    ends = [position for mark in (".", "!", "?") if (position := text.find(mark, match.end())) >= 0]
    end = min(ends) + 1 if ends else len(text)
    return text[start:end].strip()


def _policy_evidence_pair(text: str, feature_pattern: str) -> tuple[str | None, str | None]:
    positive = re.compile(
        r"\b(?:include|add|enable|support|provide|require|need|needs|want|wants|"
        r"must have|should have|with)\s+(?:(?:a|an|the|online)\s+)?"
        + feature_pattern + r"\b",
        re.IGNORECASE,
    )
    negative = re.compile(
        r"\b(?:do not|don't|does not|doesn't|no|without|exclude|disable|remove|drop|"
        r"must not|should not|not include|not need|does not need)\s+"
        r"(?:(?:a|an|the|online)\s+)?"
        + feature_pattern + r"\b",
        re.IGNORECASE,
    )
    positive_match = positive.search(text)
    negative_match = negative.search(text)
    positive_quote = _sentence_for_match(text, positive_match) if positive_match else None
    negative_quote = _sentence_for_match(text, negative_match) if negative_match else None
    # "Do not include X" also contains the words "include X"; treat the whole
    # sentence as an exclusion rather than manufacturing an internal conflict.
    if positive_quote and positive_quote == negative_quote:
        positive_quote = None
    return positive_quote, negative_quote


def _policy_evidence(text: str, feature_pattern: str) -> tuple[str | None, str | None]:
    positive_quote, negative_quote = _policy_evidence_pair(text, feature_pattern)
    if negative_quote:
        return "negative", negative_quote
    if positive_quote:
        return "positive", positive_quote
    return None, None


def detect_feature_policy_conflicts(original_text: str, followup_text: str) -> list[dict]:
    """Detect opposite in-scope/out-of-scope instructions for a bounded feature vocabulary."""
    original = str(original_text or "")
    followup = str(followup_text or "")
    conflicts = []
    for label, pattern in _FEATURE_POLICIES.items():
        original_positive, original_negative = _policy_evidence_pair(original, pattern)
        followup_positive, followup_negative = _policy_evidence_pair(followup, pattern)
        if original == followup:
            opposing = bool(original_positive and original_negative)
            original_quote, followup_quote = original_positive, original_negative
        else:
            opposing = bool(
                (original_positive and followup_negative)
                or (original_negative and followup_positive)
            )
            original_quote = original_positive or original_negative
            followup_quote = followup_positive or followup_negative
        if not opposing:
            continue
        conflicts.append({
            "type": "feature_scope",
            "field": label.title(),
            "original_evidence": original_quote,
            "followup_evidence": followup_quote,
            "reason": f"The request or client follow-up contains opposing instructions about {label}. Keep this scope decision unresolved.",
            "question": f"Should {label} be included in the agreed project scope or excluded?",
        })
    return conflicts


def detect_followup_conflicts(original_text: str, followup_text: str) -> list[dict]:
    """Detect supported payment-policy and explicit-deadline conflicts across messages."""
    from app.rules.vague_terms import has_conflicting_deadlines

    original = str(original_text or "")
    followup = str(followup_text or "")
    conflicts = detect_feature_policy_conflicts(original, followup)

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
