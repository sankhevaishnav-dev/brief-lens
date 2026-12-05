
def _normalize(value: str) -> str:
    """Normalize text for reliable comparison."""
    return " ".join(str(value).strip().casefold().split())


def _build_question(gap: str) -> str:
    """Create a clear client question for a missing project detail."""
    label = _normalize(gap)

    question_templates = {
        "project deadline": "What is the exact deadline for completing the project?",
        "deadline": "What is the exact deadline for completing the project?",
        "project budget": "What budget has been allocated for this project?",
        "budget": "What budget has been allocated for this project?",
        "number of pages": "How many pages should the website include?",
        "pages": "How many pages should the website include?",
        "payment method": "Which payment methods should the website support?",
        "payment methods": "Which payment methods should the website support?",
        "delivery and pickup": "Should the website support delivery, pickup, or both?",
        "delivery/pickup": "Should the website support delivery, pickup, or both?",
        "content owner": "Who will provide the website content?",
        "acceptance criteria": "What criteria will be used to approve the completed project?",
    }

    return question_templates.get(
        label,
        f"Could you clarify the project requirement for {gap}?",
    )


def generate_questions_for_blockers(
    missing_fields: list[dict],
    critical_blockers: list[str],
    existing_questions: list[dict],
) -> list[dict]:
    """
    Generate high-priority questions only for confirmed missing fields.
    Preserve existing questions and avoid duplicates.
    """
    questions = list(existing_questions or [])

    missing_lookup = {
        _normalize(item.get("field", ""))
        for item in (missing_fields or [])
        if item.get("field")
    }

    existing_gaps = {
        _normalize(question.get("linked_gap", ""))
        for question in questions
        if question.get("linked_gap")
    }

    existing_question_texts = {
        _normalize(question.get("question", ""))
        for question in questions
        if question.get("question")
    }

    for blocker in critical_blockers or []:
        gap = str(blocker).strip()

        if not gap:
            continue

        normalized_gap = _normalize(gap)

        if normalized_gap not in missing_lookup:
            continue

        if normalized_gap in existing_gaps:
            continue

        question_text = _build_question(gap)
        normalized_question = _normalize(question_text)

        if normalized_question in existing_question_texts:
            continue

        questions.append(
            {
                "question": question_text,
                "priority": "high",
                "linked_gap": gap,
            }
        )

        existing_gaps.add(normalized_gap)
        existing_question_texts.add(normalized_question)

    return questions
