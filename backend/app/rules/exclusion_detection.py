import re


def is_explicitly_excluded(field_name: str, original_text: str) -> bool:
    field = field_name.casefold()

    keywords = {
        "payment": r"payments?|online payment|checkout",
        "ordering": r"online ordering|online orders?|ordering",
        "delivery": r"delivery|pickup",
        "booking": r"table booking|table reservation|restaurant reservation|book a table|reserve a table|booking system",
        "reservation": r"table booking|table reservation|restaurant reservation|book a table|reserve a table|booking system",
    }

    terms = next(
        (pattern for key, pattern in keywords.items() if key in field),
        None,
    )

    if not terms:
        return False

    negative = (
        r"no|without|exclude|excluding|not required|not needed|"
        r"do not need|don't need|does not need|doesn't need|"
        r"do not include|don't include|does not include|doesn't include|not include"
    )

    # Evaluate contrastive clauses independently so one feature's negation
    # cannot accidentally exclude a different feature.
    clauses = re.split(
        r"[.!?;\n]+|\b(?:but|however|whereas|although|yet)\b",
        original_text,
        flags=re.IGNORECASE,
    )

    patterns = [
        rf"\b(?:{negative})\b[^.!?;\n]{{0,80}}\b(?:{terms})\b",
        rf"\b(?:{terms})\b[^.!?;\n]{{0,50}}\b(?:not required|not needed|excluded|disabled)\b",
    ]

    return any(
        re.search(pattern, clause, re.IGNORECASE)
        for clause in clauses
        for pattern in patterns
    )
