from app.rules.contradiction_detection import detect_feature_policy_conflicts


def test_detects_opposing_feature_instructions_in_same_request():
    conflicts = detect_feature_policy_conflicts(
        "Include a contact form. Do not include a contact form.",
        "Include a contact form. Do not include a contact form.",
    )
    assert len(conflicts) == 1
    assert conflicts[0]["field"] == "Contact Form"
    assert conflicts[0]["original_evidence"] == "Include a contact form."
    assert conflicts[0]["followup_evidence"] == "Do not include a contact form."


def test_do_not_include_phrase_is_not_misread_as_positive_requirement():
    conflicts = detect_feature_policy_conflicts(
        "Do not include a contact form.",
        "Do not include a contact form.",
    )
    assert conflicts == []
