
def deduplicate_requirements(requirements: list) -> list:
    """Remove repeated requirement statements while retaining the strongest evidence."""
    unique = {}
    for item in requirements:
        text = str(item.get("text", "")).strip()
        key = " ".join(re.sub(r"[^a-z0-9]+", " ", text.casefold()).split())
        if not key:
            continue
        current = unique.get(key)
        if current is None:
            unique[key] = item
            continue
        # Prefer an Unclear status if either duplicate carries a valid ambiguity.
        if item.get("status") == "Unclear":
            current["status"] = "Unclear"
            current["reason"] = item.get("reason") or current.get("reason", "")
        # Keep a source quote when the first duplicate had none.
        if not current.get("source_quote") and item.get("source_quote"):
            current["source_quote"] = item["source_quote"]
            current["verification_status"] = item.get("verification_status", "quote_not_found")
    return list(unique.values())


def extract_explicit_page_count(original_text: str) -> str:
    """Extract a clearly stated page count so later AI edits cannot erase it."""
    patterns = (
        r"\\b(\\d{1,3})\\s*[- ]?page\\b",
        r"\\b(?:website|site)\\s+(?:with|of)\\s+(\\d{1,3})\\s+pages?\\b",
        r"\\b(\\d{1,3})\\s+pages?\\s+(?:website|site)\\b",
    )
    for pattern in patterns:
        match = re.search(pattern, original_text, re.IGNORECASE)
        if match:
            return f"{match.group(1)} pages"
    return ""


def has_conflicting_deadlines(original_text: str) -> bool:
    """Detect two or more distinct dates explicitly tied to project deadlines."""
    date_pattern = r"\\b(?:by|before|no later than|deadline(?: is)?|launch(?: by| on)?)\\s+(\\d{1,2}(?:st|nd|rd|th)?\\s+[A-Za-z]+\\s+\\d{4}|[A-Za-z]+\\s+\\d{1,2}(?:st|nd|rd|th)?,?\\s+\\d{4}|\\d{4}-\\d{2}-\\d{2})"
    dates = {m.group(1).casefold() for m in re.finditer(date_pattern, original_text, re.IGNORECASE)}
    return len(dates) > 1
