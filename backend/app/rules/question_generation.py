def _normalize(value: str) -> str:
    return " ".join(str(value).strip().casefold().split())


def canonical_gap(value: str) -> str:
    """Map alternate AI/checklist labels to one stable requirement key."""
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


def _question_mentions_gap(question: str, gap: str) -> bool:
    """Check whether question wording explicitly covers a gap category."""
    text = _normalize(question)
    markers = {
        "deadline": ("deadline", "timeline", "launch date", "ready by", "what date", "when should", "when is"),
        "pages": ("page", "pages", "site structure"),
        "features": ("feature", "functionality", "capabilities", "should the website include"),
        "budget": ("budget", "cost", "spend"),
        "payment": ("payment", "checkout", "pay"),
        "delivery": ("delivery", "pickup", "shipping"),
        "content": ("content", "copy", "text", "who will provide"),
        "acceptance": ("approve", "approval", "acceptance", "completion criteria"),
        "booking_details": ("booking", "reservation", "party size", "time slot"),
        "design_preferences": ("design", "visual style", "colours", "colors", "typography", "reference website"),
        "target_audience": ("target audience", "intended audience", "who is the audience"),
        "platform": ("platform", "ios", "android", "web, desktop"),
        "user_roles": ("user role", "permissions", "types of users"),
        "authentication": ("authentication", "sign in", "login"),
        "integrations": ("integration", "external service", "external system"),
        "data_requirements": ("data", "storage", "store", "process"),
        "software_purpose": ("problem", "purpose", "solve"),
    }
    return any(marker in text for marker in markers.get(gap, (gap.replace("_", " "),)))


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
            "payment": "Should online payments be enabled at launch, or should customers place orders and pay on delivery? Please confirm the launch payment policy.",
            "delivery": "Should the website support delivery, pickup, or both?",
            "content": "Who will provide the website content?",
            "features": "Which features should the website include?",
            "target_audience": "Who is the intended target audience for the website?",
            "booking_details": "What party sizes, available dates and time slots, and booking confirmation or cancellation rules should the table-booking system support?",
            "design_preferences": "What visual style should the website use? Please share reference websites, preferred colours, typography, or other examples of the look you want.",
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
    """Return one focused question per distinct unresolved field."""
    del critical_blockers  # Priority is sourced from the final, authoritative missing-field list.
    missing_by_gap = {}
    for item in missing_fields or []:
        field = str(item.get("field", "")).strip()
        gap = canonical_gap(field)
        if field and gap and gap not in missing_by_gap:
            missing_by_gap[gap] = item

    questions_by_gap = {}
    for item in existing_questions or []:
        linked_gap = str(item.get("linked_gap", "")).strip()
        question_text = str(item.get("question", "")).strip()
        gap = canonical_gap(linked_gap)
        if gap not in missing_by_gap or not question_text or gap in questions_by_gap:
            continue

        # Reject compound AI questions that ask about multiple unresolved topics.
        mentioned_gaps = {
            candidate for candidate in missing_by_gap
            if _question_mentions_gap(question_text, candidate)
        }
        if mentioned_gaps - {gap}:
            continue

        questions_by_gap[gap] = {
            "question": question_text,
            "priority": missing_by_gap[gap].get("priority", "medium"),
            "linked_gap": missing_by_gap[gap].get("field", linked_gap),
        }

    questions = []
    for gap, item in missing_by_gap.items():
        field = str(item.get("field", "")).strip()
        questions.append(questions_by_gap.get(gap) or {
            "question": _build_question(field, project_type),
            "priority": item.get("priority", "medium"),
            "linked_gap": field,
        })
    return questions
