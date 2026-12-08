from app.rules.contradiction_detection import detect_followup_conflicts


def test_followup_detects_payment_policy_conflict_and_keeps_message_provenance():
    original = "Build an online store. Do not enable online payments."
    followup = "Actually, accept online payments at launch."
    conflicts = detect_followup_conflicts(original, followup)

    assert len(conflicts) == 1
    assert conflicts[0]["type"] == "payment_policy"
    assert conflicts[0]["original_evidence"]
    assert conflicts[0]["followup_evidence"]
    assert "confirm" in conflicts[0]["question"].casefold()


def test_followup_detects_changed_explicit_deadline():
    original = "The website must launch by 15 December 2026."
    followup = "We need the launch by 20 December 2026 instead."
    conflicts = detect_followup_conflicts(original, followup)

    assert len(conflicts) == 1
    assert conflicts[0]["type"] == "deadline"
    assert "15 December 2026" in conflicts[0]["original_evidence"]
    assert "20 December 2026" in conflicts[0]["followup_evidence"]


def test_followup_without_opposing_payment_or_deadline_returns_no_supported_conflicts():
    conflicts = detect_followup_conflicts(
        "Build a website by 15 December 2026.",
        "Please use a blue colour palette and include the contact form.",
    )
    assert conflicts == []
