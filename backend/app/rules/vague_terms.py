import re

VAGUE_TERMS = {
    "modern": "The design style is not clearly defined.",
    "simple": "The expected level of simplicity is unclear.",
    "premium": "The intended premium design direction is subjective and needs concrete examples or criteria.",
    "asap": "No exact deadline has been provided.",
    "quickly": "The required completion date is unclear.",
    "soon": "No exact deadline has been provided.",
    "next month": "This is a relative deadline; an exact calendar date is required.",
    "next week": "This is a relative deadline; an exact calendar date is required.",
    "this month": "This is a relative deadline; an exact calendar date is required.",
    "end of the month": "This is a relative deadline; an exact calendar date is required.",
    "end of month": "This is a relative deadline; an exact calendar date is required.",
    "as soon as possible": "No exact deadline has been provided.",
    "user-friendly": "The expected usability requirements are unclear.",
    "attractive": "The visual preferences are not specified.",
    "professional": "The expected professional style is not defined."
}


def detect_vague_terms(original_text: str) -> list:
    """Identify vague terms while preserving exact source wording."""
    detected_terms = []

    for term, reason in VAGUE_TERMS.items():
        pattern = re.compile(rf"\b{re.escape(term)}\b", re.IGNORECASE)

        for match in pattern.finditer(original_text):
            detected_terms.append({
                "term": term,
                "source_quote": match.group(),
                "status": "Unclear",
                "reason": reason
            })

    return detected_terms


def _extract_clear_core_requirement_quote(source_quote: str) -> str | tuple[str, str]:
    """Return a contiguous, explicit core request when only its design modifier is vague.

    This deliberately handles the common website wording pattern without inventing
    a paraphrased source quote. The returned quote must remain an exact substring.
    """
    core_quote = re.sub(
        r"\s+with\s+(?:a\s+)?(?:(?:simple|premium|modern|attractive|beautiful|professional)\s*,?\s*)+(?:design|look|style)\b.*$",
        "",
        source_quote,
        flags=re.IGNORECASE,
    ).strip(" ,;:-.")
    normalized_source = source_quote.strip().strip(" ,;:-.")
    if core_quote and core_quote != normalized_source and re.search(r"\b(?:website|web\s+site|site|app|application|software|dashboard|online\s+store)\b", core_quote, re.IGNORECASE):
        return core_quote

    # Preserve the clear deliverable in short requests with vague modifiers,
    # e.g. "Build a modern website quickly." The quote remains exact source text.
    core_match = re.search(
        r"\b(build|create|develop|make)\s+(?:a|an|the)\s+(?:modern|simple|premium|attractive|beautiful|professional)\s+(website|web\s+site|site|app|application)\b",
        source_quote,
        re.IGNORECASE,
    )
    if core_match:
        action, noun = core_match.group(1), core_match.group(2)
        article = "an" if noun.casefold().startswith(("app", "application")) else "a"
        return (f"{action} {article} {noun}", noun)
    return ""


def apply_vague_terms_to_requirements(requirements: list, vague_results: list) -> list:
    """Separate vague modifiers from a clear core requirement when safe to do so."""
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
            original_requirement_quote = matching_requirement.get("source_quote", "")
            core_requirement = _extract_clear_core_requirement_quote(original_requirement_quote)
            if core_requirement:
                # Keep the explicit deliverable Confirmed with exact source evidence.
                core_text, core_quote = (
                    core_requirement if isinstance(core_requirement, tuple)
                    else (core_requirement, core_requirement)
                )
                matching_requirement["text"] = core_text
                matching_requirement["source_quote"] = core_quote
                matching_requirement["status"] = "Confirmed"
                matching_requirement["reason"] = ""
                requirements.append({
                    "text": f"Unclear wording: {quote}",
                    "status": "Unclear",
                    "source_quote": quote,
                    "verification_status": "quote_found",
                    "reason": vague_item["reason"],
                })
            else:
                matching_requirement["status"] = "Unclear"
                matching_requirement["reason"] = vague_item["reason"]
        else:
            requirements.append({
                "text": f"Unclear wording: {quote}",
                "status": "Unclear",
                "source_quote": quote,
                "verification_status": "quote_found",
                "reason": vague_item["reason"],
            })

    return requirements


def has_ambiguous_deadline(original_text: str) -> bool:
    """Return True when the request uses relative rather than exact deadline wording."""
    patterns = (
        r"\bsoon\b",
        r"\bquickly\b",
        r"\basap\b",
        r"\bas soon as possible\b",
        r"\bnext month\b",
        r"\bnext week\b",
        r"\bthis month\b",
        r"\b(?:by )?the end of (?:the )?month\b",
        r"\bin \d+ (?:days?|weeks?|months?)\b",
    )
    return any(re.search(pattern, original_text, re.IGNORECASE) for pattern in patterns)


def extract_deadline_dates(original_text: str) -> list:
    """Return exact date strings explicitly tied to deadlines, excluding labelled milestones."""
    date_pattern = re.compile(
        r"\b(?:by|before|no later than|deadline(?:\s+is)?|"
        r"launch(?:\s+by|\s+on)?)\s+"
        r"(\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+(?:\s+\d{4})?|"
        r"[A-Za-z]+\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?|"
        r"\d{4}-\d{2}-\d{2})",
        re.IGNORECASE,
    )

    dates = []
    for match in date_pattern.finditer(original_text):
        preceding_text = original_text[max(0, match.start() - 24):match.start()]
        if re.search(r"\bmilestone\s*$", preceding_text, re.IGNORECASE):
            continue
        dates.append(match.group(1))
    return dates


def has_conflicting_deadlines(original_text: str) -> bool:
    """Detect distinct dates presented as project deadlines, excluding labelled milestones."""
    normalized_dates = {
        " ".join(date.casefold().replace(",", "").split())
        for date in extract_deadline_dates(original_text)
    }
    return len(normalized_dates) > 1
