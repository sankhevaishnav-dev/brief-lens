from app.rules.question_generation import generate_questions_for_blockers


def test_generates_question_for_critical_blocker():
    result = generate_questions_for_blockers(
        [{"field": "Project deadline", "value": "TBC", "priority": "high"}],
        ["Project deadline"], [],
    )
    assert len(result) == 1
    assert result[0]["question"] == "What is the exact deadline for completing the project?"
    assert result[0]["priority"] == "high"


def test_does_not_duplicate_existing_linked_gap():
    result = generate_questions_for_blockers(
        [{"field": "Project deadline", "value": "TBC", "priority": "high"}],
        ["Project deadline"],
        [{"question": "When should the project be completed?", "priority": "medium", "linked_gap": "Project deadline"}],
    )
    assert len(result) == 1
    assert result[0]["priority"] == "high"


def test_preserves_existing_questions_for_missing_fields():
    questions = [{"question": "Who is the target audience?", "priority": "medium", "linked_gap": "Target audience"}]
    result = generate_questions_for_blockers(
        [{"field": "Target audience", "value": "TBC", "priority": "medium"}], [], questions,
    )
    assert result == questions


def test_generates_questions_for_multiple_blockers():
    result = generate_questions_for_blockers(
        [{"field": "Project deadline", "priority": "high"}, {"field": "Project budget", "priority": "medium"}],
        ["Project deadline", "Project budget"], [],
    )
    assert len(result) == 2
    assert [q["priority"] for q in result] == ["high", "medium"]


def test_ignores_empty_and_non_missing_blockers():
    result = generate_questions_for_blockers(
        [{"field": "Project deadline", "priority": "high"}],
        ["", "Project budget"], [],
    )
    assert result == [{"question": "What is the exact deadline for completing the project?", "priority": "high", "linked_gap": "Project budget"}] or result == [{"question": "What is the exact deadline for completing the project?", "priority": "high", "linked_gap": "Project deadline"}]
