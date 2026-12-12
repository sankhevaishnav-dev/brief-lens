"""Labelled deadline-conflict cases for the Round 3 evaluation set."""
from app.rules.vague_terms import (
    extract_deadline_dates,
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
