import re


_PAYMENT_POSITIVE = re.compile(
    r"[^.!?]*(?:wants?\s+(?:customers?\s+)?to\s+pay\s+online|"
    r"online payments?(?:\s+functionality)?\s+(?:must|should|need to)\s+be\s+enabled|"
    r"(?:include|includes|including|enable|enables|enabling|accept|accepts|offering|offer)\s+(?:online\s+)?payments?(?:\s+functionality)?|"
    r"accept\s+online payments?|enable\s+online payments?|"
    r"(?:must|should|need to)\s+allow\s+(?:customers?\s+)?to\s+pay\s+online|"
    r"allow\s+(?:customers?\s+)?to\s+pay\s+online)[^.!?]*[.!?]?",
    re.IGNORECASE,
)
_PAYMENT_NEGATIVE = re.compile(
    r"[^.!?]*(?:online payments?(?:\s+functionality)?\s+(?:must|should|need to)\s+not\s+be\s+(?:enabled|included|required)|"
    r"online payments?(?:\s+functionality)?\s+(?:is|are)\s+not\s+(?:included|required|enabled)|"
    r"(?:do\s+not|don't|must not|should not)\s+enable\s+online payments?(?:\s+functionality)?|"
    r"(?:do not|don't|must not|should not)\s+include\s+(?:online\s+)?payments?(?:\s+functionality)?|"
    r"no\s+online payments?|online payments?\s+(?:are|is)\s+not\s+required|online payments?\s+(?:must|should)\s+remain\s+disabled)[^.!?]*[.!?]?",
    re.IGNORECASE,
)


def detect_payment_policy_conflict(original_text: str) -> dict | None:
    """Find explicit opposing online-payment instructions and preserve both quotes."""
    clauses = [
        clause.strip()
        for clause in re.split(r"(?<=[.!?])\s+|[;\n]+", original_text)
        if clause.strip()
    ]
    # A negated clause must never satisfy the positive side merely because it
    # contains the verb "include", "enable", or "offer".
    positive_quote = next(
        (
            clause for clause in clauses
            if _PAYMENT_POSITIVE.search(clause)
            and not _PAYMENT_NEGATIVE.search(clause)
        ),
        None,
    )
    negative_quote = next(
        (clause for clause in clauses if _PAYMENT_NEGATIVE.search(clause)),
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



_SCOPE_CONFLICTS = {
    "Online ordering": {
        "feature": r"online ordering|online orders?|orders? online",
        "positive": r"\b(?:include|need|require|support|enable|offer|provide|accept|take|can place|must have|should have)\b|\b(?:is|are|must be|should be)\s+(?:in|within)\s+(?:the\s+)?(?:project\s+)?scope\b|(?<!not )\bpart of (?:the )?(?:project )?scope\b",
        "negative": r"\b(?:no|without|exclude|excluded|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|must not be included|should not include|should not be included|disabled)\b|\b(?:is|are|must be|should be)\s+out of\s+(?:the\s+)?(?:project\s+)?scope\b|\bnot part of (?:the )?(?:project )?scope\b|\bexcluded from (?:the )?(?:project )?scope\b",
        "question": "Should online ordering be included in the project scope or excluded?",
    },
    "Delivery": {
        "feature": r"delivery|shipping",
        "positive": r"\b(?:include|need(?:ed)?|require(?:d)?|support|enable|offer|provide|must have|should have|available|offered)\b|\b(?:is|are|must be|should be)\s+(?:in|within)\s+(?:the\s+)?(?:project\s+)?scope\b|(?<!not )\bpart of (?:the )?(?:project )?scope\b",
        "negative": r"\b(?:no|without|exclude|excluded|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|must not be included|should not include|should not be included|disabled)\b|\b(?:is|are|must be|should be)\s+out of\s+(?:the\s+)?(?:project\s+)?scope\b|\bnot part of (?:the )?(?:project )?scope\b|\bexcluded from (?:the )?(?:project )?scope\b",
        "question": "Should delivery be included in the project scope or excluded?",
    },
    "Pickup": {
        "feature": r"pickup|pick up|collection",
        "positive": r"\b(?:include|need(?:ed)?|require(?:d)?|support|enable|offer|provide|must have|should have|available|offered)\b|\b(?:is|are|must be|should be)\s+(?:in|within)\s+(?:the\s+)?(?:project\s+)?scope\b|(?<!not )\bpart of (?:the )?(?:project )?scope\b",
        "negative": r"\b(?:no|without|exclude|excluded|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|must not be included|should not include|should not be included|disabled)\b|\b(?:is|are|must be|should be)\s+out of\s+(?:the\s+)?(?:project\s+)?scope\b|\bnot part of (?:the )?(?:project )?scope\b|\bexcluded from (?:the )?(?:project )?scope\b",
        "question": "Should pickup be included in the project scope or excluded?",
    },
    "Table booking": {
        "feature": r"table booking|table reservations?|book a table|reserve a table",
        "positive": r"\b(?:include|need|require|support|enable|offer|provide|must have|should have)\b|\b(?:is|are|must be|should be)\s+(?:in|within)\s+(?:the\s+)?(?:project\s+)?scope\b|(?<!not )\bpart of (?:the )?(?:project )?scope\b",
        "negative": r"\b(?:no|without|exclude|excluded|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|must not be included|should not include|should not be included|disabled)\b|\b(?:is|are|must be|should be)\s+out of\s+(?:the\s+)?(?:project\s+)?scope\b|\bnot part of (?:the )?(?:project )?scope\b|\bexcluded from (?:the )?(?:project )?scope\b",
        "question": "Should table booking be included in the project scope or excluded?",
    },
    "Booking and cancellation rules": {
        "feature": r"appointment cancellation|cancel(?:ling)? appointments?|appointment cancellations?",
        "positive": r"\b(?:must|should)\s+(?:support|include|enable)\s+appointment cancellations?\b|\b(?:allow(?:s|ed|ing)?|enable(?:s|d)?|support(?:s|ed)?|users? can)\b[^.!?]{0,60}\bcancel(?:ling)? appointments?\b|\b(?:is|are|must be|should be)\s+(?:in|within)\s+(?:the\s+)?(?:project\s+)?scope\b|(?<!not )\bpart of (?:the )?(?:project )?scope\b",
        "negative": r"\b(?:must|should|need to)\s+not\s+be\s+available\s+to\s+users?\b|\b(?:do not|don't|must not|should not)\s+allow\s+users?\s+to\s+cancel\b|\bno\s+appointment cancellations?\b|\b(?:is|are|must be|should be)\s+out of\s+(?:the\s+)?(?:project\s+)?scope\b|\bnot part of (?:the )?(?:project )?scope\b|\bexcluded from (?:the )?(?:project )?scope\b",
        "question": "Should users be allowed to cancel appointments, or should appointment cancellation be disabled for users?",
    },
    "Authentication": {
        "feature": r"authentication|user login|login|log[ -]?in|sign[ -]?in",
        "positive": r"\b(?:include|need|require|support|enable|must have|should have|users? must|users? should)\b|\b(?:is|are|must be|should be)\s+(?:in|within)\s+(?:the\s+)?(?:project\s+)?scope\b|(?<!not )\bpart of (?:the )?(?:project )?scope\b",
        "negative": r"\b(?:no|without|exclude|excluded|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|must not be included|should not include|should not be included|disabled)\b|\b(?:is|are|must be|should be)\s+out of\s+(?:the\s+)?(?:project\s+)?scope\b|\bnot part of (?:the )?(?:project )?scope\b|\bexcluded from (?:the )?(?:project )?scope\b",
        "question": "Should user authentication be included or should the application work without sign-in?",
    },
    "External integrations": {
        "feature": r"integrations?|integrate with external systems?",
        "positive": r"\b(?:include|need|require|support|must have|should have|integrate|connect)\b|\b(?:is|are|must be|should be)\s+(?:in|within)\s+(?:the\s+)?(?:project\s+)?scope\b|(?<!not )\bpart of (?:the )?(?:project )?scope\b",
        "negative": r"\b(?:no|without|exclude|excluded|excluding|not required|not needed|do not include|don't include|does not include|doesn't include|must not include|must not be included|should not include|should not be included)\b|\b(?:is|are|must be|should be)\s+out of\s+(?:the\s+)?(?:project\s+)?scope\b|\bnot part of (?:the )?(?:project )?scope\b|\bexcluded from (?:the )?(?:project )?scope\b",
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
                and (
                    re.search(rules["positive"], clause, re.IGNORECASE)
                    or re.search(r"\b(?:is|are)\s+(?:explicitly\s+)?required\b", clause, re.IGNORECASE)
                )
                # Phrases such as "must not include" contain a positive verb.
                # Exclude a negated clause from the positive side so clause
                # order cannot hide a later, genuinely positive instruction.
                and not re.search(rules["negative"], clause, re.IGNORECASE)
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
