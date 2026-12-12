"""Deterministic normalization for required human-readable brief fields."""


def ensure_project_overview(brief: dict, original_request: str) -> dict:
    """Use the client's exact request as the overview when the model leaves it blank."""
    if not str(brief.get("project_overview", "")).strip():
        brief["project_overview"] = str(original_request).strip()
    return brief
