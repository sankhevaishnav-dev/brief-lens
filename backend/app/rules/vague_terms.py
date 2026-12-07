import re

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
    """Identify vague terms while preserving exact source wording."""
    detected_terms = []

    for term, reason in VAGUE_TERMS.items():
        pattern = re.compile(rf"\\b{re.escape(term)}\\b", re.IGNORECASE)

        for match in pattern.finditer(original_text):
            detected_terms.append({
                "term": term,
                "source_quote": match.group(),
                "status": "Unclear",
                "reason": reason
            })

    return detected_terms


def apply_vague_terms_to_requirements(requirements: list, vague_results: list) -> list:
    """Update an existing requirement when its source quote contains a vague term."""
    for vague_item in vague_results:
        quote = vague_item["source_quote"]
        pattern = re.compile(rf"\b{re.escape(quote)}\b", re.IGNORECASE)

        matching_requirement = next(
            (
                requirement
                for requirement in requirements
                if pattern.search(requirement.get("source_quote", ""))
            ),
            None,
        )

        if matching_requirement:
            matching_requirement["status"] = "Unclear"
            matching_requirement["reason"] = vague_item["reason"]
        else:
            requirements.append({
                "text": f"Vague wording: {quote}",
                "status": "Unclear",
                "source_quote": quote,
                "verification_status": "quote_found",
                "reason": vague_item["reason"],
            })

    return requirements
