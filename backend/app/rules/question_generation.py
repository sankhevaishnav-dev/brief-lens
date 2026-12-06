def _normalize(value: str) -> str:
    return " ".join(str(value).strip().casefold().split())


def canonical_gap(value: str) -> str:
    """Map alternate AI labels to one stable requirement key."""
    label = _normalize(value).replace("_", " ")
    if any(word in label for word in ("deadline", "timeline", "launch date")):
        return "deadline"
    if "platform" in label:
        return "platform"
    if "page" in label:
        return "pages"
    if "payment" in label or "checkout" in label:
        return "payment"
    if "budget" in label:
        return "budget"
    if any(word in label for word in ("delivery", "pickup", "shipping")):
        return "delivery"
    if "content" in label:
        return "content"
    if "completion" in label or "acceptance" in label:
        return "acceptance"
    if "booking" in label or "reservation" in label:
        return "booking_details"
    if any(word in label for word in ("design", "aesthetic", "visual style")):
        return "design_preferences"
    if "feature" in label or "functionality" in label:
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
    if "target audience" in label:
        return "target_audience"
    return label


def _build_question(gap: str, project_type: str = "website") -> str:
    label = canonical_gap(gap)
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
            "target_audience": "Who is the intended target audience for the website?",
            "booking_details": "What party sizes, available dates and time slots, and booking confirmation or cancellation rules should the table-booking system support?",
            "design_preferences": "What visual style should the website use? Please share reference websites, preferred colours, typography, or examples of the simple or premium look you want.",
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
    """Generate exactly one correctly linked question for each distinct missing field."""
    del existing_questions  # Deterministic questions prevent mismatched AI gap labels.
    questions = []
    seen_gaps = set()
    for item in missing_fields or []:
        field = str(item.get("field", "")).strip()
        gap = canonical_gap(field)
        if not field or not gap or gap in seen_gaps:
            continue
        questions.append({
            "question": _build_question(field, project_type),
            "priority": item.get("priority", "medium"),
            "linked_gap": field,
        })
        seen_gaps.add(gap)
    return questions
