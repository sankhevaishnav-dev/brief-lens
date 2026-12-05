
from app.rules.question_generation import generate_questions_for_blockers


def test_generates_question_for_critical_blocker():
    result = generate_questions_for_blockers(
        missing_fields=[
            {
                "field": "Project deadline",
                "value": "TBC",
                "priority": "high",
            }
        ],
        critical_blockers=["Project deadline"],
        existing_questions=[],
    )

    assert len(result) == 1
    assert result[0]["question"] == (
        "What is the exact deadline for completing the project?"
    )
    assert result[0]["priority"] == "high"
    assert result[0]["linked_gap"] == "Project deadline"


def test_does_not_duplicate_existing_linked_gap():
    existing_questions = [
        {
            "question": "When should the project be completed?",
            "priority": "high",
            "linked_gap": "Project deadline",
        }
    ]

    result = generate_questions_for_blockers(
        missing_fields=[
            {"field": "Project deadline", "value": "TBC"}
        ],
        critical_blockers=["Project deadline"],
        existing_questions=existing_questions,
    )

    assert len(result) == 1
    assert result[0]["question"] == (
        "When should the project be completed?"
    )


def test_preserves_existing_questions():
    existing_questions = [
        {
            "question": "Who is the target audience?",
            "priority": "medium",
            "linked_gap": "Target audience",
        }
    ]

    result = generate_questions_for_blockers(
        missing_fields=[],
        critical_blockers=[],
        existing_questions=existing_questions,
    )

    assert result == existing_questions


def test_generates_questions_for_multiple_blockers():
    result = generate_questions_for_blockers(
        missing_fields=[
            {"field": "Project deadline", "value": "TBC"},
            {"field": "Project budget", "value": "TBC"},
        ],
        critical_blockers=[
            "Project deadline",
            "Project budget",
        ],
        existing_questions=[],
    )

    assert len(result) == 2
    assert all(question["priority"] == "high" for question in result)
    assert result[0]["linked_gap"] == "Project deadline"
    assert result[1]["linked_gap"] == "Project budget"


def test_ignores_empty_blocker_labels():
    result = generate_questions_for_blockers(
        missing_fields=[],
        critical_blockers=["", "   "],
        existing_questions=[],
    )

    assert result == []


def test_ignores_blockers_not_present_in_missing_fields():
    result = generate_questions_for_blockers(
        missing_fields=[
            {"field": "Project deadline", "value": "TBC"}
        ],
        critical_blockers=[
            "Project deadline",
            "Project budget",
        ],
        existing_questions=[],
    )

    assert len(result) == 1
    assert result[0]["linked_gap"] == "Project deadline"
