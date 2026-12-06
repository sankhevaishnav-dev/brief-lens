
def _normalize(value: str) -> str:
    return " ".join(str(value).strip().casefold().split())


def _canonical_gap(value: str) -> str:
    label = _normalize(value)

    if any(word in label for word in ("deadline", "timeline", "launch date")):
        return "deadline"
    if any(word in label for word in ("page", "pages")):
        return "pages"
    if "payment" in label or "checkout" in label:
        return "payment"
    if "budget" in label:
        return "budget"
    if "delivery" in label or "pickup" in label:
        return "delivery"
    if "content" in label:
        return "content"
    if "completion" in label or "acceptance" in label:
        return "acceptance"

    return label


def _build_question(gap: str) -> str:
    label = _canonical_gap(gap)

    templates = {
        "deadline": "What is the exact deadline for completing the project?",
        "budget": "What budget has been allocated for this project?",
        "pages": "How many pages should the website include?",
        "payment": "Which payment methods should the website support?",
        "delivery": "Should the website support delivery, pickup, or both?",
        "content": "Who will provide the website content?",
        "acceptance": "What criteria will be used to approve the completed project?",
    }

    return templates.get(label, f"Could you clarify {gap}?")


def generate_questions_for_blockers(
    missing_fields: list[dict],
    critical_blockers: list[str],
    existing_questions: list[dict],
) -> list[dict]:

    questions = []
    seen_gaps = set()

    for question in existing_questions or []:
        gap = _canonical_gap(question.get("linked_gap", ""))
        text = _normalize(question.get("question", ""))

        if not text or gap in seen_gaps:
            continue

        questions.append(question)
        seen_gaps.add(gap)

    missing_lookup = {
        _canonical_gap(item.get("field", ""))
        for item in missing_fields or []
        if item.get("field")
    }

    for blocker in critical_blockers or []:
        gap = _canonical_gap(blocker)

        if not gap or gap not in missing_lookup or gap in seen_gaps:
            continue

        questions.append({
            "question": _build_question(blocker),
            "priority": "high",
            "linked_gap": blocker,
        })

        seen_gaps.add(gap)

    return questions
