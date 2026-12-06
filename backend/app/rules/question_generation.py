def _normalize(value: str) -> str:
    return " ".join(str(value).strip().casefold().split())


def _canonical_gap(value: str) -> str:
    label = _normalize(value)

    if any(word in label for word in ("deadline", "timeline", "launch date")):
        return "deadline"
    if "platform" in label:
        return "platform"
    if any(word in label for word in ("page", "pages")):
        return "pages"
    if "payment" in label or "checkout" in label:
        return "payment"
    if "budget" in label:
        return "budget"
    if "delivery" in label or "pickup" in label or "shipping" in label:
        return "delivery"
    if "content" in label:
        return "content"
    if "completion" in label or "acceptance" in label:
        return "acceptance"
    if "feature" in label:
        return "features"
    if "user role" in label or "intended users" in label:
        return "user_roles"
    if "authentication" in label or "login" in label:
        return "authentication"
    if "integration" in label:
        return "integrations"
    if "data" in label or "storage" in label:
        return "data_requirements"
    if "purpose" in label:
        return "software_purpose"

    return label


def _build_question(gap: str, project_type: str = "website") -> str:
    label = _canonical_gap(gap)

    common_templates = {
        "deadline": "What is the exact deadline for completing the project?",
        "budget": "What budget has been allocated for this project?",
        "acceptance": "What criteria will be used to approve the completed project?",
    }
    project_templates = {
        "website": {
            "pages": "How many pages should the website include?",
            "payment": "Which payment methods should the website support?",
            "delivery": "Should the website support delivery, pickup, or both?",
            "content": "Who will provide the website content?",
            "features": "Which features should the website include?",
        },
        "mobile_app": {
            "platform": "Should the app support iOS, Android, or both?",
            "features": "Which core features should the mobile app include?",
            "user_roles": "Which types of users will use the app, and what can each do?",
            "authentication": "How should users sign in to the app?",
            "integrations": "Which external services or systems must the app integrate with?",
        },
        "general_software": {
            "software_purpose": "What problem should the software solve?",
            "user_roles": "Who will use the software, and what permissions does each role need?",
            "features": "Which core capabilities should the software provide?",
            "platform": "Where should the software run (web, desktop, mobile, or another environment)?",
            "integrations": "Which external systems must the software integrate with?",
            "data_requirements": "What data must the software store, process, or manage?",
        },
    }

    templates = {**common_templates, **project_templates.get(project_type, {})}
    return templates.get(label, f"Could you clarify {gap}?")


def generate_questions_for_blockers(
    missing_fields: list[dict],
    critical_blockers: list[str],
    existing_questions: list[dict],
    project_type: str = "website",
) -> list[dict]:
    """Keep one question per gap and align its priority with the missing-field record."""
    priority_by_gap = {
        _canonical_gap(item.get("field", "")): item.get("priority", "medium")
        for item in missing_fields or []
        if item.get("field")
    }
    questions = []
    seen_gaps = set()

    for question in existing_questions or []:
        gap = _canonical_gap(question.get("linked_gap", ""))
        text = _normalize(question.get("question", ""))

        if not text or not gap or gap not in priority_by_gap or gap in seen_gaps:
            continue

        normalized = dict(question)
        normalized["priority"] = priority_by_gap[gap]
        questions.append(normalized)
        seen_gaps.add(gap)

    for blocker in critical_blockers or []:
        gap = _canonical_gap(blocker)

        if not gap or gap not in priority_by_gap or gap in seen_gaps:
            continue

        questions.append({
            "question": _build_question(blocker, project_type),
            "priority": priority_by_gap[gap],
            "linked_gap": blocker,
        })
        seen_gaps.add(gap)

    return questions
