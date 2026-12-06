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
    assert len(result) == 1
    assert result[0]["question"] == "Who is the intended target audience for the website?"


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
    assert len(result) == 1
    assert result[0]["linked_gap"] == "Project deadline"


def test_deduplicates_semantically_equivalent_missing_fields():
    result = generate_questions_for_blockers(
        [
            {"field": "Page count and structure", "priority": "high"},
            {"field": "Number of pages", "priority": "high"},
            {"field": "Required features", "priority": "high"},
            {"field": "Required website features", "priority": "high"},
            {"field": "Content owner", "priority": "medium"},
            {"field": "Who provides website content", "priority": "medium"},
        ],
        [], [],
    )
    assert len(result) == 3
    assert [item["linked_gap"] for item in result] == [
        "Page count and structure", "Required features", "Content owner"
    ]


def test_generates_booking_specific_question_for_restaurant():
    result = generate_questions_for_blockers(
        [{"field": "Table booking details", "priority": "high"}],
        ["Table booking details"], [],
        project_type="website",
    )
    assert len(result) == 1
    assert "party sizes" in result[0]["question"]
    assert "time slots" in result[0]["question"]
    assert result[0]["linked_gap"] == "Table booking details"


def test_generates_design_preference_question_for_subjective_style():
    result = generate_questions_for_blockers(
        [{"field": "Design preferences", "priority": "medium"}],
        [], [],
        project_type="website",
    )
    assert len(result) == 1
    assert "reference websites" in result[0]["question"]
    assert "colours" in result[0]["question"]
    assert result[0]["linked_gap"] == "Design preferences"
