"""Labelled deadline-conflict cases for the Round 3 evaluation set."""
from app.rules.vague_terms import (
    extract_deadline_dates,
    extract_deadline_dates_missing_year,
    has_incomplete_deadline_year,
    has_ambiguous_deadline,
    has_conflicting_deadlines,
)


LABELLED_DEADLINE_CASES_V1 = [
    {
        "id": "DL01",
        "text": "The project must be completed by 15 July 2027. Launch by 1 August 2027.",
        "conflict": True,
        "dates": ["15 July 2027", "1 August 2027"],
    },
    {
        "id": "DL02",
        "text": "Deadline 15 July 2027. The launch is on 15 July 2027.",
        "conflict": False,
        "dates": ["15 July 2027"],
    },
    {
        "id": "DL03",
        "text": "Complete the project by 2027-07-15.",
        "conflict": False,
        "dates": ["2027-07-15"],
    },
    {
        "id": "DL04",
        "text": "Milestone 1: 10 July 2027. Final deadline is 15 July 2027.",
        "conflict": False,
        "dates": ["15 July 2027"],
    },
    {
        "id": "DL05",
        "text": "The event is on 10 July 2027 and the project deadline is 15 July 2027.",
        "conflict": False,
        "dates": ["15 July 2027"],
    },
    {
        "id": "DL06",
        "text": "Finish by 15 July 2027, but the deadline is 20 July 2027.",
        "conflict": True,
        "dates": ["15 July 2027", "20 July 2027"],
    },
]


def test_labelled_deadline_conflict_set_v1():
    for case in LABELLED_DEADLINE_CASES_V1:
        assert extract_deadline_dates(case["text"]) == case["dates"], case["id"]
        assert has_conflicting_deadlines(case["text"]) is case["conflict"], case["id"]


def test_deadline_conflict_normalizes_case_and_spacing():
    request = "Deadline 15 July 2027. Launch by 15 JULY 2027."
    assert has_conflicting_deadlines(request) is False


def test_ambiguous_relative_deadlines_remain_separate_from_date_conflicts():
    assert has_ambiguous_deadline("We need this completed soon.") is True
    assert has_conflicting_deadlines("We need this completed soon.") is False


def test_multiple_deadline_dates_keep_exact_source_quotes():
    request = "Complete by 15 July 2027; launch no later than 1 August 2027."
    dates = extract_deadline_dates(request)
    assert dates == ["15 July 2027", "1 August 2027"]
    assert all(date in request for date in dates)
    assert has_conflicting_deadlines(request) is True

def test_conflicting_deadline_gap_generates_clarification_question():
    from app.rules.question_generation import generate_questions_for_blockers

    questions = generate_questions_for_blockers(
        missing_fields=[{
            "field": "Project deadline",
            "value": "TBC",
            "priority": "high",
        }],
        critical_blockers=["Project deadline"],
        existing_questions=[],
        project_type="website",
    )

    assert len(questions) == 1
    assert questions[0]["linked_gap"] == "Project deadline"
    assert questions[0]["priority"] == "high"
    assert "exact deadline" in questions[0]["question"].casefold()

SCV3_DEADLINE_CASES = [
    (
        "D01",
        "Build the site by 10 June 2027. Launch must happen by 20 June 2027.",
        False,
        ["10 June 2027", "20 June 2027"],
    ),
    (
        "D02",
        "The same first release is due on 1 August 2027. The client says that first release is due on 15 August 2027 instead.",
        True,
        ["1 August 2027", "15 August 2027"],
    ),
    (
        "D03",
        "Finish design by 5 May 2027 and launch by 20 May 2027.",
        False,
        ["5 May 2027", "20 May 2027"],
    ),
    (
        "D04",
        "The project starts on 1 April 2027 and must be completed within six weeks.",
        False,
        [],
    ),
    (
        "D05",
        "The client first asks for delivery on 10 July, then confirms 10 July is the final agreed date.",
        False,
        ["10 July", "10 July"],
    ),
]


def test_scv3_deadline_cases_v1():
    for case_id, text, expected_conflict, expected_dates in SCV3_DEADLINE_CASES:
        assert extract_deadline_dates(text) == expected_dates, case_id
        assert has_conflicting_deadlines(text) is expected_conflict, case_id

SCV3_DEADLINE_EDGE_CASES = [
    (
        "D06",
        "Build the site by 1 June 2027. Build revisions are due by 5 June 2027. Launch by 10 June 2027.",
        True,
        ["1 June 2027", "5 June 2027", "10 June 2027"],
    ),
    (
        "D07",
        "Build the site by 10 June 2027, and the overall project must finish by 20 June 2027.",
        False,
        ["10 June 2027", "20 June 2027"],
    ),
]


def test_scv3_deadline_edge_cases_v1():
    for case_id, text, expected_conflict, expected_dates in SCV3_DEADLINE_EDGE_CASES:
        assert extract_deadline_dates(text) == expected_dates, case_id
        assert has_conflicting_deadlines(text) is expected_conflict, case_id


def test_deadline_without_year_is_flagged_for_clarification():
    request = "Build a website by 15 December."
    assert extract_deadline_dates_missing_year(request) == ["15 December"]
    assert has_incomplete_deadline_year(request) is True


def test_deadline_with_year_is_not_flagged_as_incomplete():
    request = "Build a website by 15 December 2026."
    assert extract_deadline_dates_missing_year(request) == []
    assert has_incomplete_deadline_year(request) is False


def test_mixed_deadline_mentions_only_flag_the_date_missing_its_year():
    request = "Design by 10 December 2026 and launch by 15 December."
    assert extract_deadline_dates_missing_year(request) == ["15 December"]
    assert has_incomplete_deadline_year(request) is True
