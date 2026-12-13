import re


_PAYMENT_POSITIVE = re.compile(
    r"[^.!?]*(?:wants?\s+(?:customers?\s+)?to\s+pay\s+online|"
    r"online payments?\s+(?:must|should|need to)\s+be\s+enabled|"
    r"accept\s+online payments?|enable\s+online payments?|"
    r"(?:must|should|need to)\s+allow\s+(?:customers?\s+)?to\s+pay\s+online|"
    r"allow\s+(?:customers?\s+)?to\s+pay\s+online)[^.!?]*[.!?]?",
    re.IGNORECASE,
)
_PAYMENT_NEGATIVE = re.compile(
    r"[^.!?]*(?:online payments?\s+(?:must|should|need to)\s+not\s+be\s+(?:enabled|included|required)|"
    r"do\s+not\s+enable\s+online payments?|"
    r"(?:do not|don't|must not|should not)\s+include\s+online payments?|"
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



_SCOPE_CONFLICTS = {
    "Online ordering": {
        "feature": r"online ordering|online orders?|orders? online",
        "positive": r"\b(?:include|need|require|support|enable|offer|provide|accept|take|must have|should have)\b",
        "negative": r"\b(?:no|without|exclude|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|should not include|disabled)\b",
        "question": "Should online ordering be included in the project scope or excluded?",
    },
    "Delivery": {
        "feature": r"delivery|shipping",
        "positive": r"\b(?:include|need(?:ed)?|require(?:d)?|support|enable|offer|provide|must have|should have|available|offered)\b",
        "negative": r"\b(?:no|without|exclude|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|should not include|disabled)\b",
        "question": "Should delivery be included in the project scope or excluded?",
    },
    "Pickup": {
        "feature": r"pickup|pick up|collection",
        "positive": r"\b(?:include|need(?:ed)?|require(?:d)?|support|enable|offer|provide|must have|should have|available|offered)\b",
        "negative": r"\b(?:no|without|exclude|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|should not include|disabled)\b",
        "question": "Should pickup be included in the project scope or excluded?",
    },
    "Table booking": {
        "feature": r"table booking|table reservations?|book a table|reserve a table",
        "positive": r"\b(?:include|need|require|support|enable|offer|provide|must have|should have)\b",
        "negative": r"\b(?:no|without|exclude|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|should not include|disabled)\b",
        "question": "Should table booking be included in the project scope or excluded?",
    },
    "Booking and cancellation rules": {
        "feature": r"appointment cancellation|cancel(?:ling)? appointments?|appointment cancellations?",
        "positive": r"\b(?:allow(?:s|ed|ing)?|enable(?:s|d)?|support(?:s|ed)?|users? can)\b[^.!?]{0,60}\bcancel(?:ling)? appointments?\b",
        "negative": r"\b(?:must|should|need to)\s+not\s+be\s+available\s+to\s+users?\b|\b(?:do not|don't|must not|should not)\s+allow\s+users?\s+to\s+cancel\b|\bno\s+appointment cancellations?\b",
        "question": "Should users be allowed to cancel appointments, or should appointment cancellation be disabled for users?",
    },
    "Authentication": {
        "feature": r"authentication|user login|login|log[ -]?in|sign[ -]?in",
        "positive": r"\b(?:include|need|require|support|enable|must have|should have|users? must|users? should)\b",
        "negative": r"\b(?:no|without|exclude|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|should not include|disabled)\b",
        "question": "Should user authentication be included or should the application work without sign-in?",
    },
    "External integrations": {
        "feature": r"integrations?|integrate with external systems?",
        "positive": r"\b(?:include|need|require|support|must have|should have|integrate|connect)\b",
        "negative": r"\b(?:no|without|exclude|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|should not include)\b",
        "question": "Are external integrations required or should they be excluded from scope?",
    },
}


def detect_scope_conflicts(original_text: str) -> list[dict]:
    """Detect explicit include-versus-exclude conflicts for non-payment scope items.

    Each side is returned as an exact source clause. Clauses are separated at
    sentence boundaries and contrast words so a negation for one feature does
    not accidentally cancel another feature.
    """
    clauses = [
        clause.strip()
        for clause in re.split(
            r"[.!?;\n]+|\b(?:but|however|whereas|although|yet)\b",
            original_text,
            flags=re.IGNORECASE,
        )
        if clause.strip()
    ]
    conflicts = []
    for field, rules in _SCOPE_CONFLICTS.items():
        positive_clause = next(
            (
                clause for clause in clauses
                if re.search(rules["feature"], clause, re.IGNORECASE)
                and re.search(rules["positive"], clause, re.IGNORECASE)
            ),
            None,
        )
        negative_clause = next(
            (
                clause for clause in clauses
                if re.search(rules["feature"], clause, re.IGNORECASE)
                and re.search(rules["negative"], clause, re.IGNORECASE)
            ),
            None,
        )
        if positive_clause and negative_clause and positive_clause != negative_clause:
            conflicts.append({
                "field": field,
                "positive_quote": positive_clause,
                "negative_quote": negative_clause,
                "reason": f"The request both includes and excludes {field.casefold()}. Confirm one agreed scope decision.",
                "blocker": f"Conflicting {field.casefold()} scope instructions",
                "question": rules["question"],
            })
    return conflicts


_MEMBERSHIP_CONTEXT = re.compile(
    r"\b(membership|subscription|member(?:ship)? plan|membership plan)\b",
    re.IGNORECASE,
)
_MEMBERSHIP_PRICE_CONTEXT = re.compile(
    r"\b(price|pricing|fee|cost|charge|subscription|monthly|per month|/month)\b",
    re.IGNORECASE,
)
_CURRENCY_AMOUNT = re.compile(
    r"(?:\u20b9|rs\.?|inr)\s*(\d[\d,]*(?:\.\d{1,2})?)",
    re.IGNORECASE,
)


def detect_membership_price_conflict(original_text: str) -> dict | None:
    """Detect distinct prices explicitly associated with membership/subscription fees."""
    clauses = [
        clause.strip()
        for clause in re.split(r"(?<=[.!?])\s+|[;\n]+", str(original_text))
        if clause.strip()
    ]

    candidates = []
    for clause in clauses:
        if not _MEMBERSHIP_CONTEXT.search(clause):
            continue
        if not _MEMBERSHIP_PRICE_CONTEXT.search(clause):
            continue

        amounts = _CURRENCY_AMOUNT.findall(clause)
        for amount in amounts:
            normalized = amount.replace(",", "")
            try:
                numeric_amount = float(normalized)
            except ValueError:
                continue
            candidates.append((numeric_amount, clause))

    distinct = {}
    for amount, clause in candidates:
        distinct.setdefault(amount, clause)

    if len(distinct) < 2:
        return None

    entries = list(distinct.items())
    first_amount, first_quote = entries[0]
    second_amount, second_quote = entries[1]

    return {
        "field": "Membership subscription price",
        "positive_quote": first_quote,
        "negative_quote": second_quote,
        "reason": (
            "The request specifies different membership subscription prices. "
            "Confirm the approved monthly membership fee before treating pricing as settled."
        ),
        "blocker": "Conflicting membership subscription prices",
        "question": (
            f"Which monthly membership subscription price is approved: "
            f"{first_amount:g} or {second_amount:g}? Please confirm one final amount."
        ),
    }
