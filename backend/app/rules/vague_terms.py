
VAGUE_TERMS = {
    "modern": "The design style is not clearly defined.",
    "simple": "The expected level of simplicity is unclear.",
    "asap": "No exact deadline has been provided.",
    "quickly": "The required completion date is unclear.",
    "user-friendly": "The expected usability requirements are unclear.",
    "attractive": "The visual preferences are not specified.",
    "professional": "The expected professional style is not defined."
}


def detect_vague_terms(original_text: str) -> list:
    """
    Identify vague terms while preserving exact source wording.
    """

    import re

    detected_terms = []

    for term, reason in VAGUE_TERMS.items():
        pattern = re.compile(re.escape(term), re.IGNORECASE)

        for match in pattern.finditer(original_text):
            detected_terms.append({
                "term": term,
                "source_quote": match.group(),
                "status": "Unclear",
                "reason": reason
            })

    return detected_terms