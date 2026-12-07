import re


def is_explicitly_excluded(field_name: str, original_text: str) -> bool:
    field = field_name.casefold()

    keywords = {
        "payment": r"payments?|online payment|checkout",
        "ordering": r"online ordering|ordering",
        "delivery": r"delivery|pickup",
    }

    terms = next(
        (pattern for key, pattern in keywords.items() if key in field),
        None,
    )

    if not terms:
        return False

    negative = (
        r"no|without|exclude|excluding|not required|not needed|"
        r"do not need|don't need|does not need|doesn't need"
    )

    # Contrastive clauses must be evaluated independently. Otherwise a
    # negation for one feature ("no delivery") can incorrectly suppress a
    # different feature requested after "but" ("online ordering is required").
    clauses = re.split(
        r"[.!?;\\n]+|\\b(?:but|however|whereas|although|yet)\\b",
        original_text,
        flags=re.IGNORECASE,
    )

    patterns = [
        rf"\\b(?:{negative})\\b[^.!?;\\n]{{0,80}}\\b(?:{terms})\\b",
        rf"\\b(?:{terms})\\b[^.!?;\\n]{{0,50}}\\b(?:not required|not needed|excluded|disabled)\\b",
    ]

    return any(
        re.search(pattern, clause, re.IGNORECASE)
        for clause in clauses
        for pattern in patterns
    )
