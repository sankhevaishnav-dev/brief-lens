from app.rules.gap_detection import is_field_applicable
from app.rules.question_generation import canonical_gap


def calculate_readiness_score(
    checklist: dict,
    missing_fields: list[dict],
    original_request: str,
) -> dict:
    """Calculate completeness and expose whether unresolved gaps block review."""
    applicable_fields = [
        field for field in checklist.get("fields", [])
        if is_field_applicable(field.get("field", ""), original_request)
    ]

    unresolved_keys = {
        canonical_gap(item.get("field", ""))
        for item in missing_fields or []
        if item.get("field")
    }

    unresolved = [
        field for field in applicable_fields
        if canonical_gap(field.get("label", field.get("field", ""))) in unresolved_keys
        or canonical_gap(field.get("field", "")) in unresolved_keys
    ]
    total = len(applicable_fields)
    resolved = total - len(unresolved)
    critical_unresolved = [
        field.get("label", field.get("field", ""))
        for field in unresolved
        if field.get("critical", False)
    ]

    # A high percentage must never imply readiness while a critical decision
    # remains open. Keep the numeric score for transparency, but make the
    # decision state explicit for the UI and downstream consumers.
    if critical_unresolved:
        readiness_status = "Blocked"
    elif unresolved:
        readiness_status = "Needs clarification"
    elif total:
        readiness_status = "Ready for review"
    else:
        readiness_status = "Insufficient information"

    return {
        "score": round((resolved / total) * 100) if total else None,
        "status": readiness_status,
        "resolved_fields": resolved,
        "total_fields": total,
        "unresolved_fields": [
            field.get("label", field.get("field", "")) for field in unresolved
        ],
        "critical_unresolved": critical_unresolved,
    }
