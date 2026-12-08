from app.rules.contradiction_detection import detect_feature_policy_conflicts


def test_followup_detects_feature_scope_reversal_and_preserves_both_quotes():
    original = "Build a website with a contact form and blog."
    followup = "Actually, do not include the contact form, but keep the blog."

    conflicts = detect_feature_policy_conflicts(original, followup)

    assert len(conflicts) == 1
    assert conflicts[0]["type"] == "feature_scope"
    assert conflicts[0]["field"] == "Contact Form"
    assert "contact form" in conflicts[0]["original_evidence"].casefold()
    assert "do not include" in conflicts[0]["followup_evidence"].casefold()


def test_followup_that_repeats_same_feature_scope_is_not_a_conflict():
    conflicts = detect_feature_policy_conflicts(
        "Build a website with a contact form.",
        "Please keep the contact form in scope.",
    )
    assert conflicts == []


def test_followup_reconciliation_includes_feature_scope_conflicts():
    from app.rules.contradiction_detection import detect_followup_conflicts

    conflicts = detect_followup_conflicts(
        "Build a website with a contact form.",
        "The client says do not include a contact form.",
    )
    assert len(conflicts) == 1
    assert conflicts[0]["type"] == "feature_scope"
    assert conflicts[0]["field"] == "Contact Form"
