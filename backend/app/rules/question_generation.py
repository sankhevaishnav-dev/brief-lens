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
    Add a high-priority client question for each critical blocker.
    Keep existing AI-generated questions and avoid duplicate linked gaps.
    """
    questions = list(existing_questions or [])

    existing_gaps = {
        _normalize(question.get("linked_gap", ""))
        for question in questions
        if question.get("linked_gap")
    }

    for blocker in critical_blockers or []:
        gap = str(blocker).strip()

        if not gap:
            continue

        normalized_gap = _normalize(gap)

        if normalized_gap in existing_gaps:
            continue

        questions.append(
            {
                "question": _build_question(gap),
                "priority": "high",
                "linked_gap": gap,
            }
        )

        existing_gaps.add(normalized_gap)

    return questions