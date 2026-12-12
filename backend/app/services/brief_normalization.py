"""Deterministic normalization for required human-readable brief fields."""


def ensure_project_overview(brief: dict, original_request: str) -> dict:
    """Use the client's exact request as the overview when the model leaves it blank."""
    if not str(brief.get("project_overview", "")).strip():
        brief["project_overview"] = str(original_request).strip()
    return brief


def confirm_explicit_broad_website_request(requirements: list, original_request: str) -> list:
    """Keep an explicitly requested website confirmed even when its scope is broad."""
    import re

    explicit_website_request = re.search(
        r"\\b(?:build|create|make|develop|need|want)\\b[^.!?\\n]{0,120}\\bwebsite\\b",
        original_request,
        re.IGNORECASE,
    )
    if not explicit_website_request:
        return requirements

    for requirement in requirements:
        quote = str(requirement.get("source_quote", ""))
        text = str(requirement.get("text", ""))
        if (
            "website" in text.casefold()
            and quote
            and quote in original_request
            and "website" in quote.casefold()
        ):
            requirement["status"] = "Confirmed"
            requirement["reason"] = "The request explicitly asks for a website; its scope remains unresolved separately."
    return requirements
