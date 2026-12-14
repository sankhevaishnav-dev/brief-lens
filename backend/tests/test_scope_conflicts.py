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

# V1 is retained as a frozen baseline. V2 adds broader phrasing and controls.
LABELLED_SCOPE_CASES_V2 = LABELLED_SCOPE_CASES_V1 + [
    {
        "id": "SC12",
        "text": "The app must support online orders. Online orders are not required.",
        "conflict": "Online ordering",
    },
    {
        "id": "SC13",
        "text": "Shipping must be available. Shipping is not needed.",
        "conflict": "Delivery",
    },
    {
        "id": "SC14",
        "text": "Include pickup. No pickup is required.",
        "conflict": "Pickup",
    },
    {
        "id": "SC15",
        "text": "Provide table reservations. Table reservations are not needed.",
        "conflict": "Table booking",
    },
    {
        "id": "SC16",
        "text": "Users should sign in. Sign-in is not required.",
        "conflict": "Authentication",
    },
    {
        "id": "SC17",
        "text": "Integrate with external systems. No integrations are required.",
        "conflict": "External integrations",
    },
    {
        "id": "SC18",
        "text": "No online ordering is required, but the site must provide delivery.",
        "conflict": None,
    },
    {
        "id": "SC19",
        "text": "The site must display delivery information. The client has not decided on delivery.",
        "conflict": None,
    },
    {
        "id": "SC20",
        "text": "Pickup is available, whereas delivery is excluded.",
        "conflict": None,
    },
    {
        "id": "SC21",
        "text": "The project needs a catalogue and contact form, with no account login.",
        "conflict": None,
    },
    {
        "id": "SC22",
        "text": "The website should explain integrations, but no external integrations are required.",
        "conflict": None,
    },
    {
        "id": "SC23",
        "text": "Customers can browse menu items and view opening hours.",
        "conflict": None,
    },
    {
        "id": "SC24",
        "text": "The system must allow users to cancel appointments. Do not allow users to cancel appointments.",
        "conflict": "Booking and cancellation rules",
    },
    {
        "id": "SC25",
        "text": "No appointment cancellations are required.",
        "conflict": None,
    },
]


def test_labelled_scope_conflict_set_v2():
    for case in LABELLED_SCOPE_CASES_V2:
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


def test_conflicting_appointment_cancellation_instructions_are_detected():
    text = (
        "Build a mobile application for booking appointments. "
        "The application must allow users to cancel appointments. "
        "Appointment cancellation must not be available to users. "
        "Include user registration and login."
    )

    conflicts = detect_scope_conflicts(text)

    assert len(conflicts) == 1
    conflict = conflicts[0]
    assert conflict["field"] == "Booking and cancellation rules"
    assert conflict["positive_quote"] == (
        "The application must allow users to cancel appointments"
    )
    assert conflict["negative_quote"] == (
        "Appointment cancellation must not be available to users"
    )
    assert conflict["positive_quote"] in text
    assert conflict["negative_quote"] in text
    assert "both includes and excludes" in conflict["reason"]
    assert conflict["question"] == (
        "Should users be allowed to cancel appointments, or should appointment "
        "cancellation be disabled for users?"
    )


def test_appointment_cancellation_without_conflicting_instruction_is_not_flagged():
    text = (
        "Build an appointment booking app. "
        "The application must allow users to cancel appointments. "
        "Include user registration and login."
    )
    assert detect_scope_conflicts(text) == []


def test_negated_clause_before_positive_clause_still_detects_conflict():
    text = (
        "Online ordering must not be included. "
        "Online ordering is required."
    )
    conflicts = detect_scope_conflicts(text)
    assert len(conflicts) == 1
    assert conflicts[0]["field"] == "Online ordering"
    assert conflicts[0]["negative_quote"] == "Online ordering must not be included"
    assert conflicts[0]["positive_quote"] == "Online ordering is required"
