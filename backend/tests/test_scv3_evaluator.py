"""Integrity checks for the separately versioned SCV3 candidate runner."""
from collections import Counter

from app.rules.contradiction_detection import detect_scope_conflicts, detect_page_count_conflict
from app.rules.vague_terms import has_conflicting_deadlines
from scripts.evaluate_scv3 import EXPECTED_FIELDS, SUPPORTED_CASE_IDS, parse_cases, run_available_detectors
from scv3_labelled_cases import SCV3_CASES


def test_scv3_parser_reads_exactly_38_unique_candidate_rows():
    cases = parse_cases()
    case_ids = [case["id"] for case in cases]

    assert len(cases) == 38
    assert len(set(case_ids)) == 38
    assert set(case_ids) == {
        *(f"D{i:02d}" for i in range(1, 6)),
        *(f"S{i:02d}" for i in range(1, 7)),
        *(f"O{i:02d}" for i in range(1, 7)),
        *(f"A{i:02d}" for i in range(1, 5)),
        *(f"I{i:02d}" for i in range(1, 5)),
        *(f"R{i:02d}" for i in range(1, 6)),
        *(f"N{i:02d}" for i in range(1, 9)),
    }


def test_scv3_category_counts_match_the_benchmark_specification():
    counts = Counter(case["category"] for case in parse_cases())

    assert counts == {
        "dates": 5,
        "scope": 6,
        "ordering-payment-delivery": 6,
        "authentication-access": 4,
        "integration-platform": 4,
        "client-reply-vs-prior": 5,
        "negative-control": 8,
    }


def test_scv3_supported_subset_is_explicit_and_remaining_cases_stay_unsupported():
    case_ids = {case["id"] for case in parse_cases()}

    assert SUPPORTED_CASE_IDS == {
        "D01", "D02", "D03", "D04", "D05", "A04", "R02", "R04", "R01", "R03", "R05", "O02", "O05",
        "I01", "I04", "S01", "S02", "S03", "S04", "S05",
        "N01", "N02", "N03", "N04", "N05", "N06", "N07", "N08"
    }
    assert SUPPORTED_CASE_IDS <= case_ids
    assert len(case_ids - SUPPORTED_CASE_IDS) == 11


def test_all_declared_positive_scope_cases_reach_the_expected_detector():
    cases = {case["id"]: case for case in parse_cases()}

    for case_id, expected_fields in EXPECTED_FIELDS.items():
        detected = run_available_detectors(cases[case_id]["text"])
        assert {item["field"] for item in detected} == set(expected_fields)



def test_scv3_python_fixture_matches_the_markdown_source_of_truth():
    markdown_cases = {
        case["id"]: (case["category"], case["text"], case["label"])
        for case in parse_cases()
    }
    fixture_cases = {
        case["id"]: (case["category"], case["text"], case["label"])
        for case in SCV3_CASES
    }

    assert fixture_cases == markdown_cases


def test_available_detectors_execute_for_all_38_scv3_inputs():
    cases = parse_cases()
    outputs = [run_available_detectors(case["text"]) for case in cases]

    assert len(outputs) == 38
    assert all(isinstance(output, list) for output in outputs)
    # Unsupported categories still receive a diagnostic invocation; their
    # outputs remain excluded from the scored metric denominator.
    assert len(cases) - len(SUPPORTED_CASE_IDS) == 14


def test_scv3_date_cases_have_a_validated_conflict_adapter():
    cases = {case["id"]: case for case in parse_cases()}

    assert has_conflicting_deadlines(cases["D01"]["text"]) is False
    assert has_conflicting_deadlines(cases["D02"]["text"]) is True
    assert has_conflicting_deadlines(cases["D03"]["text"]) is False
    assert has_conflicting_deadlines(cases["D04"]["text"]) is False
    assert has_conflicting_deadlines(cases["D05"]["text"]) is False

    detected = run_available_detectors(cases["D02"]["text"])
    deadline = [item for item in detected if item["field"] == "Deadline"]
    assert len(deadline) == 1
    assert deadline[0]["positive_quote"] == "1 August 2027"
    assert deadline[0]["negative_quote"] == "15 August 2027"


def test_scv3_authentication_and_client_reply_adapters_are_narrowly_scored():
    cases = {case["id"]: case for case in parse_cases()}

    auth = run_available_detectors(cases["A04"]["text"])
    assert [item["field"] for item in auth] == ["Authentication"]

    reply = run_available_detectors(cases["R02"]["text"])
    assert [item["field"] for item in reply] == ["Payment method"]
    assert reply[0]["positive_quote"] == "Client reply: enable online payment."
    assert reply[0]["negative_quote"] == "Prior confirmed requirement: no online payment."

    # Role-specific access and separate negative controls must not be
    # incorrectly promoted into conflicts by the broader adapter.
    for case_id in ("A02", "A03", "N06"):
        assert not any(
            item["field"] == "Authentication"
            for item in run_available_detectors(cases[case_id]["text"])
        )


def test_scv3_online_ordering_conflict_is_detected_without_flagging_compatible_ordering():
    cases = {case["id"]: case for case in parse_cases()}
    detected = run_available_detectors(cases["O02"]["text"])
    ordering = [item for item in detected if item["field"] == "Online ordering"]
    assert len(ordering) == 1
    assert ordering[0]["positive_quote"] == "Customers can place orders online"
    assert ordering[0]["negative_quote"] == "Online ordering must be excluded"

    # Compatible ordering/payment and browsing/in-store checkout remain negative.
    for case_id in ("O01", "O06"):
        assert not any(
            item["field"] == "Online ordering"
            for item in run_available_detectors(cases[case_id]["text"])
        )


def test_scv3_payment_policy_conflict_detects_remain_disabled_wording():
    cases = {case["id"]: case for case in parse_cases()}
    detected = run_available_detectors(cases["O05"]["text"])
    payment = [item for item in detected if item["field"] == "Payment method"]
    assert len(payment) == 1
    assert payment[0]["positive_quote"] == "Online payment must be enabled."
    assert payment[0]["negative_quote"] == "Online payment must remain disabled."

    for case_id in ("O01", "O03", "O04", "O06", "N02"):
        assert not any(
            item["field"] == "Payment method"
            for item in run_available_detectors(cases[case_id]["text"])
        )



def test_scv3_client_reply_page_count_change_is_detected():
    cases = {case["id"]: case for case in parse_cases()}
    detected = run_available_detectors(cases["R01"]["text"])
    page_count = [item for item in detected if item["field"] == "Page count"]
    assert len(page_count) == 1
    assert "five pages" in page_count[0]["positive_quote"]
    assert "three pages" in page_count[0]["negative_quote"]
    assert detect_page_count_conflict("The site must contain five pages.") is None


def test_scv3_client_reply_pickup_and_login_conflicts_are_detected():
    cases = {case["id"]: case for case in parse_cases()}
    pickup = [item for item in run_available_detectors(cases["R03"]["text"]) if item["field"] == "Pickup"]
    auth = [item for item in run_available_detectors(cases["R05"]["text"]) if item["field"] == "Authentication"]
    assert len(pickup) == 1
    assert len(auth) == 1


def test_scv3_client_reply_launch_date_conflict_is_detected():
    cases = {case["id"]: case for case in parse_cases()}
    text = cases["R04"]["text"]
    assert has_conflicting_deadlines(text) is True
    detected = run_available_detectors(text)
    deadline = [item for item in detected if item["field"] == "Deadline"]
    assert len(deadline) == 1
    assert deadline[0]["positive_quote"] == "10 July"
    assert deadline[0]["negative_quote"] == "20 July"


def test_scv3_blanket_integration_exclusions_conflict_but_provider_choice_does_not():
    cases = {case["id"]: case for case in parse_cases()}
    for case_id in ("I01", "I04"):
        detected = run_available_detectors(cases[case_id]["text"])
        integrations = [item for item in detected if item["field"] == "External integrations"]
        assert len(integrations) == 1

    for case_id in ("I02", "I03"):
        assert not any(item["field"] == "External integrations" for item in run_available_detectors(cases[case_id]["text"]))


def test_scv3_appointment_cancellation_conflict_is_detected():
    cases = {case["id"]: case for case in parse_cases()}
    detected = run_available_detectors(cases["S05"]["text"])
    cancellation = [
        item for item in detected
        if item["field"] == "Booking and cancellation rules"
    ]
    assert len(cancellation) == 1
    assert cancellation[0]["positive_quote"] == "The app must support appointment cancellation"
    assert cancellation[0]["negative_quote"] == "Users must not be allowed to cancel appointments"
