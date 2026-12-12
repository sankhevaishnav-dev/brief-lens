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
        r"\b(?:build|create|make|develop|need|want)\b[^.!?\n]{0,120}\bwebsite\b",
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



def filter_missing_fields_to_checklist(
    missing_fields: list,
    checklist: dict,
    original_request: str = "",
) -> list:
    """Discard non-checklist gaps and feature gaps already answered by source evidence."""
    import re
    from app.rules.question_generation import canonical_gap

    checklist_keys = set()
    for field in checklist.get("fields", []):
        checklist_keys.add(canonical_gap(field.get("field", "")))
        checklist_keys.add(canonical_gap(field.get("label", "")))

    explicit_feature_evidence = bool(re.search(
        r"\b(homepage|product listing|product detail|shopping cart|wishlist|"
        r"product search|filters?|reviews?|order tracking|admin dashboard|"
        r"registration|secure login|payment gateway|notifications?|analytics|"
        r"inventory management|sales reports|task assignment|progress tracking|"
        r"table booking|table reservations?|restaurant reservations?|book a table|"
        r"reserve a table|appointment booking|appointment scheduling)\b",
        str(original_request),
        re.IGNORECASE,
    ))

    return [
        item for item in (missing_fields or [])
        if canonical_gap(item.get("field", "")) in checklist_keys
        and not (
            canonical_gap(item.get("field", "")) == "features"
            and explicit_feature_evidence
        )
    ]



def sanitize_unsupported_generic_website_inferences(
    brief: dict,
    deliverables: list,
    original_request: str,
) -> tuple[dict, list]:
    """Remove generic audience/objective and functionality claims not stated by the client."""
    import re

    text = str(original_request)
    broad_website_request = bool(re.search(
        r"\\b(?:build|create|make|develop|need|want)\\b[^.!?\\n]{0,120}\\bwebsite\\b",
        text,
        re.IGNORECASE,
    ))
    if not broad_website_request:
        return brief, deliverables

    # These stock phrases infer an audience or objective from the fact that a
    # business website was requested. Preserve any client-specified alternatives.
    audience = str(brief.get("target_audience", "")).strip()
    if audience and re.search(
        r"^(?:customers|potential customers|visitors)\\s+of\\s+(?:the|this|our|their)\\s+",
        audience,
        re.IGNORECASE,
    ):
        brief["target_audience"] = ""

    objective = str(brief.get("objectives", "")).strip()
    if objective and re.search(
        r"^(?:provide|establish|create)\\s+(?:an?\\s+)?(?:online presence|digital presence)\\b",
        objective,
        re.IGNORECASE,
    ):
        brief["objectives"] = ""

    # A generic request for a website does not establish that it will be
       fully functional. Only neutralize this stock promise when no concrete
    # website capability is named in the source request.
    explicit_capability = re.search(
        r"\\b(gallery|contact form|booking|reservation|online orders?|e-?commerce|"
        r"shopping cart|checkout|login|authentication|payment|search|"
        r"product listing|appointment|dashboard|blog)\\b",
        text,
        re.IGNORECASE,
    )
    if not explicit_capability:
        for item in deliverables or []:
            description = str(item.get("desc", ""))
            if re.search(
                r"\\b(?:fully\\s+)?functional\\s+website\\b|"
                r"\\bcomplete\\s+(?:end[- ]to[- ]end\\s+)?website\\b",
                description,
                re.IGNORECASE,
            ):
                item["desc"] = "Website deliverable; functionality and detailed scope to be confirmed."

    return brief, deliverables
