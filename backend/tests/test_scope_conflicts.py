"""Labelled conflict cases for the Round 3 scope-conflict detector (v1)."""
from app.rules.contradiction_detection import detect_scope_conflicts


LABELLED_SCOPE_CASES_V1 = [
    {
        "id": "SC01",
        "text": "We need online ordering. No online ordering is required.",
        "conflict": "Online ordering",
    },
    {
        "id": "SC02",
        "text": "Delivery must be available. No delivery is required.",
        "conflict": "Delivery",
    },
    {
        "id": "SC03",
        "text": "Include table booking. No table booking is needed.",
        "conflict": "Table booking",
    },
    {
        "id": "SC04",
        "text": "Users must log in. No login is required.",
        "conflict": "Authentication",
    },
    {
        "id": "SC05",
        "text": "Integrate with external systems. No integrations are required.",
        "conflict": "External integrations",
    },
    {
        "id": "SC06",
        "text": "No delivery, but online ordering is required.",
        "conflict": None,
    },
    {
        "id": "SC07",
        "text": "No table booking, but online ordering is required.",
        "conflict": None,
    },
    {
        "id": "SC08",
        "text": "The bakery website needs online ordering and delivery.",
        "conflict": None,
    },
    {
        "id": "SC09",
        "text": "No delivery, but pickup is required.",
        "conflict": None,
    },
    {
        "id": "SC10",
        "text": "Delivery must be available. No delivery is required.",
        "conflict": "Delivery",
    },
    {
        "id": "SC11",
        "text": "No pickup, but delivery is required.",
        "conflict": None,
    },
]


def test_labelled_scope_conflict_set_v1():
    for case in LABELLED_SCOPE_CASES_V1:
        conflicts = detect_scope_conflicts(case["text"])
        fields = {item["field"] for item in conflicts}
        if case["conflict"] is None:
            assert fields == set(), case["id"]
        else:
            assert fields == {case["conflict"]}, case["id"]
            conflict = conflicts[0]
            assert conflict["positive_quote"] in case["text"]
            assert conflict["negative_quote"] in case["text"]
            assert conflict["positive_quote"] != conflict["negative_quote"]



def test_multiple_independent_scope_conflicts_are_all_reported():
    text = (
        "Include online ordering. No online ordering is required. "
        "Include table booking. No table booking is needed."
    )
    conflicts = detect_scope_conflicts(text)
    assert {item["field"] for item in conflicts} == {
        "Online ordering",
        "Table booking",
    }
    for conflict in conflicts:
        assert conflict["positive_quote"] in text
        assert conflict["negative_quote"] in text


def test_feature_mention_without_opposing_instruction_is_not_a_conflict():
    text = (
        "The site may show delivery information. "
        "The client has not decided whether delivery is needed."
    )
    assert detect_scope_conflicts(text) == []
