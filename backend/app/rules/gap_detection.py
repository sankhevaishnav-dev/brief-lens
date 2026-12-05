
def detect_missing_fields(extracted_data: dict, checklist: dict) -> list:
    """
    Find checklist fields that are missing from extracted data.
    """

    missing_fields = []

    for field in checklist.get("fields", []):
        field_name = field.get("field")
        label = field.get("label", field_name)

        value = extracted_data.get(field_name)

        is_missing = (
    value is None
    or (
        isinstance(value, str)
        and (
            not value.strip()
            or value.strip().upper() == "TBC"
        )
    )
    or (isinstance(value, (list, dict)) and len(value) == 0)
)

        if is_missing:
            missing_fields.append({
                "field": field_name,
                "label": label,
                "critical": field.get("critical", False),
                "status": "TBC"
            })

    return missing_fields
