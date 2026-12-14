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
    """Keep explicit scope confirmed while isolating vague modifiers as unclear."""
    for vague_item in vague_results:
        term = str(vague_item.get("term", vague_item.get("source_quote", ""))).strip()
        quote = str(vague_item.get("source_quote", term)).strip()
        reason = str(vague_item.get("reason", ""))
        pattern = re.compile(rf"\b{re.escape(term)}\b", re.IGNORECASE)

        direct_matches = [
            item for item in requirements
            if pattern.search(str(item.get("text", "")))
        ]
        if direct_matches:
            split_core_found = False
            for item in direct_matches:
                text = str(item.get("text", "")).strip()
                evidence = str(item.get("source_quote", "")).strip()

                # A whole compound request may have been emitted as one
                # requirement. Preserve its explicit core and split the vague
                # modifier into its own independently quoted Unclear item.
                if text and evidence and text.casefold() == evidence.casefold():
                    core = _extract_clear_core_requirement_quote(evidence)
                    if core:
                        core_text, core_quote = (
                            core if isinstance(core, tuple) else (core, core)
                        )
                        item["text"] = core_text
                        item["source_quote"] = core_quote
                        item["status"] = "Confirmed"
                        item["reason"] = ""
                        item["verification_status"] = "quote_found"
                        split_core_found = True
                        continue

                item["status"] = "Unclear"
                item["reason"] = reason
                if (
                    text
                    and evidence
                    and text.casefold() == evidence.casefold()
                    and quote.casefold() in evidence.casefold()
                ):
                    # If the model returns only a compound modifier phrase
                    # (for example, "simple, premium design"), isolate each
                    # subjective term so every one receives its own reason
                    # and exact source quote.
                    item["text"] = quote
                    item["source_quote"] = quote
                elif text and evidence and text.casefold() in evidence.casefold():
                    item["source_quote"] = text
                elif not evidence:
                    item["source_quote"] = quote
                item["verification_status"] = "quote_found"
            if split_core_found and not any(
                item.get("status") == "Unclear"
                and str(item.get("source_quote", "")).casefold() == quote.casefold()
                for item in requirements
            ) and not any(
                item.get("status") == "Unclear"
                and str(item.get("source_quote", "")).casefold() == term.casefold()
                for item in requirements
            ):
                requirements.append({
                    "text": f"Unclear wording: {quote}",
                    "status": "Unclear",
                    "source_quote": quote,
                    "verification_status": "quote_found",
                    "reason": reason,
                })
            continue

        quote_matches = [
            item for item in requirements
            if pattern.search(str(item.get("source_quote", "")))
            and (
                "deadline" in str(item.get("text", "")).casefold()
                or str(item.get("text", "")).casefold() == quote.casefold()
            )
        ]
        if quote_matches:
            for item in quote_matches:
                item["status"] = "Unclear"
                item["reason"] = reason
                item["source_quote"] = str(item.get("source_quote") or quote)
                item["verification_status"] = "quote_found"
            continue

        if not any(
            item.get("status") == "Unclear"
            and str(item.get("source_quote", "")).casefold() == quote.casefold()
            for item in requirements
        ):
            requirements.append({
                "text": f"Unclear wording: {quote}",
                "status": "Unclear",
                "source_quote": quote,
                "verification_status": "quote_found",
                "reason": reason,
            })

    # Promote a separate explicit deliverable that the model downgraded only
    # because its evidence sentence also mentioned a relative deadline.
    for item in requirements:
        text = str(item.get("text", "")).strip()
        evidence = str(item.get("source_quote", "")).strip()
        reason = str(item.get("reason", "")).casefold()
        if (
            item.get("status") == "Unclear"
            and text and evidence
            and text.casefold() != evidence.casefold()
            and text.casefold() in evidence.casefold()
            and ("relative deadline" in reason or "exact calendar date" in reason)
            and re.search(r"\b(?:website|web\s+site|site|app|application|software|dashboard|online\s+store)\b", text, re.IGNORECASE)
        ):
            item["status"] = "Confirmed"
            item["reason"] = ""
            item["source_quote"] = text
            item["verification_status"] = "quote_found"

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


def _extract_deadline_mentions(original_text: str) -> list:
    """Return (date, milestone) pairs for explicitly deadline-related dates."""
    date = (
        r"(\d{4}-\d{2}-\d{2}|"
        r"\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+\s+\d{4}|"
        r"[A-Za-z]+\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?|"
        r"\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+)"
    )
    pattern = re.compile(
        r"\b(?P<trigger>no later than|due\s+on|delivery\s+on|"
        r"deadline(?:\s+is)?|before|confirms?|by|launch(?:es)?\s+on)\s+" + date,
        re.IGNORECASE,
    )

    mentions = []
    for match in pattern.finditer(original_text):
        clause_start = max(
            original_text.rfind(mark, 0, match.start())
            for mark in ".;!?"
        ) + 1
        prefix = original_text[clause_start:match.start()].strip()

        if re.search(r"\bmilestone\s*\d*\s*:?\s*$", prefix, re.IGNORECASE):
            continue

        milestone_matches = list(re.finditer(
            r"\b(overall\s+project|project|first\s+release|design|build|launch|delivery)\b",
            prefix,
            re.IGNORECASE,
        ))
        milestone = (
            re.sub(r"\s+", " ", milestone_matches[-1].group(1).casefold())
            if milestone_matches
            else "project"
        )

        mentions.append((match.group(2), milestone))

    return mentions


def extract_deadline_dates_missing_year(original_text: str) -> list:
    """Return deadline date strings that omit a four-digit year."""
    incomplete = []
    for date, _milestone in _extract_deadline_mentions(original_text):
        if not re.search(r"\b\d{4}\b", date):
            incomplete.append(date)
    return incomplete


def has_incomplete_deadline_year(original_text: str) -> bool:
    """Return True when an explicitly stated deadline date omits its year."""
    return bool(extract_deadline_dates_missing_year(original_text))


def extract_deadline_dates(original_text: str) -> list:
    """Return exact source date strings explicitly tied to deadlines."""
    return [
        date
        for date, _milestone in _extract_deadline_mentions(original_text)
    ]


def has_conflicting_deadlines(original_text: str) -> bool:
    """Detect different dates for the same deadline, not separate milestones."""
    mentions = _extract_deadline_mentions(original_text)
    if not mentions:
        return False

    normalized_dates = {
        " ".join(date.casefold().replace(",", "").split())
        for date, _milestone in mentions
    }
    if len(normalized_dates) <= 1:
        return False

    dates_by_milestone = {}
    for date, milestone in mentions:
        normalized_date = " ".join(
            date.casefold().replace(",", "").split()
        )
        dates_by_milestone.setdefault(milestone, set()).add(normalized_date)

    # Different dates for the same milestone are conflicting.
    if any(len(dates) > 1 for dates in dates_by_milestone.values()):
        return True

    milestones = set(dates_by_milestone)
    sequential_milestones = {
        "build", "design", "launch", "overall project"
    }

    # Separate sequential milestones and an explicitly stated overall
    # project finish date are compatible. A generic project deadline
    # paired with a launch deadline retains the existing conflict rule.
    if len(milestones) > 1 and milestones.issubset(sequential_milestones):
        return False

    return len(milestones) > 1
