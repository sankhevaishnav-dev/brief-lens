
def detect_critical_blockers(missing_fields: list) -> list:
    """
    Identify critical missing fields that need client clarification.
    """

    blockers = []

    for field in missing_fields:
        if field.get("critical", False):
            blockers.append({
                "field": field.get("field"),
                "label": field.get("label"),
                "status": "Needs clarification",
                "reason": "This critical project detail is missing."
            })

    return blockers
