def _normalize(value: str) -> str:
    return " ".join(str(value).strip().casefold().split())


def canonical_gap(value: str) -> str:
    """Map alternate AI/checklist labels to one stable requirement key."""
    label = _normalize(value).replace("_", " ")
    if "class capacity" in label or "booking limit" in label:
        return "class_capacity"
    if "api purpose" in label:
        return "api_purpose"
    if "operating system" in label or "target operating" in label:
        return "platforms"
    if "endpoint" in label or "api operation" in label:
        return "endpoints"
    if "data format" in label or "request and response" in label:
        return "data_formats"
    if "rate limit" in label or "usage quota" in label:
        return "rate_limits"
    if "error response" in label or "error handling" in label:
        return "error_handling"
    if "deployment environment" in label or "hosting environment" in label:
        return "deployment_environment"
    if "operating system" in label or "target operating" in label:
        return "platforms"
    if "offline" in label or "synchronisation" in label or "synchronization" in label:
        return "offline_support"
    if "installation" in label or "update process" in label:
        return "installation_updates"
    if "browser" in label and ("support" in label or "target" in label):
        return "target_browsers"
    if "extension permission" in label or "browser permission" in label:
        return "extension_permissions"
    if "browser api" in label:
        return "browser_apis"
    if "privacy" in label or "data retention" in label:
        return "data_privacy"
    if "knowledge source" in label:
        return "knowledge_sources"
    if "conversation flow" in label:
        return "conversation_flows"
    if "human handoff" in label or "escalation" in label:
        return "escalation"
    if "response boundary" in label or "response limitation" in label:
        return "response_boundaries"
    if "chatbot use case" in label or "use case" in label:
        return "use_cases"
    if "deployment channel" in label or "channel" in label:
        return "channels"
    if "distribution" in label or "extension store" in label:
        return "distribution"
    if "analytics" in label or "conversation report" in label:
        return "analytics"
    if "cancellation" in label or "booking rule" in label:
        return "booking_cancellation"
    if "class schedule" in label or "schedule and time" in label or "time zone" in label or "timezone" in label:
        return "class_schedule_details"
    if "notification channel" in label or "booking notification" in label:
        return "notification_channels"
    if "low stock" in label or "reorder threshold" in label or "stock threshold" in label:
        return "low_stock_thresholds"
    if "stock adjustment" in label or "inventory correction" in label:
        return "stock_adjustments"
    if "audit history" in label or "stock movement history" in label or "inventory history" in label:
        return "inventory_audit_history"
    if "inventory report" in label or "report format" in label or "report frequency" in label:
        return "inventory_reports"
    if "inventory unit" in label or "item identifier" in label or "sku" in label:
        return "inventory_units"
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
        "class_capacity": ("class capacity", "maximum participants", "booking limit", "waitlist"),
        "booking_cancellation": ("cancel", "cancellation", "late cancellation", "no-show"),
        "class_schedule_details": ("class schedule", "time zone", "timezone", "recurring schedule", "class duration"),
        "notification_channels": ("notification", "push", "email", "sms"),
        "low_stock_thresholds": ("low-stock", "low stock", "reorder threshold", "alert threshold"),
        "stock_adjustments": ("stock adjustment", "correct stock", "damaged", "write-off"),
        "inventory_audit_history": ("audit history", "stock movement", "inventory history", "who changed"),
        "inventory_reports": ("report format", "report frequency", "export", "inventory report"),
        "inventory_units": ("unit of measure", "units", "sku", "item identifier", "barcode"),
        "endpoints": ("endpoint", "api operation", "http method", "route"),
        "data_formats": ("data format", "json", "xml", "request body", "response body"),
        "rate_limits": ("rate limit", "usage quota", "requests per"),
        "error_handling": ("error response", "error handling", "validation error"),
        "deployment_environment": ("deployment", "hosting environment", "cloud provider"),
        "platforms": ("operating system", "windows", "macos", "linux"),
        "offline_support": ("offline", "without internet", "synchronisation", "synchronization"),
        "installation_updates": ("installation", "installer", "auto update", "update process"),
        "target_browsers": ("supported browser", "chrome", "firefox", "edge", "safari"),
        "extension_permissions": ("extension permission", "browser permission"),
        "browser_apis": ("browser api", "tabs api", "storage api", "webextension"),
        "data_privacy": ("privacy", "data retention", "personal data", "user data"),
        "knowledge_sources": ("knowledge source", "documents", "faq", "knowledge base"),
        "conversation_flows": ("conversation flow", "dialogue flow", "dialog flow"),
        "escalation": ("human handoff", "escalation", "live agent"),
        "response_boundaries": ("response boundary", "topics chatbot must not", "out of scope"),
        "use_cases": ("chatbot use case", "use case", "tasks chatbot should"),
        "channels": ("deployment channel", "messaging channel", "whatsapp", "telegram"),
        "distribution": ("extension store", "distribution", "chrome web store"),
        "analytics": ("conversation analytics", "chatbot analytics"),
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
            "class_capacity": "How many participants can book each fitness class, and should the app support a waitlist?",
            "booking_cancellation": "What are the booking, cancellation and no-show rules, including any cutoff times?",
            "class_schedule_details": "Who manages class schedules, what class durations or recurring times apply, and which time zone should be used?",
            "notification_channels": "Should booking notifications be sent by push notification, email, SMS, or a combination?",
        },
        "desktop_app": {
            "platforms": "Which operating systems must the desktop application support (Windows, macOS, Linux, or others)?",
            "features": "Which core features should the desktop application provide?",
            "user_roles": "Who will use the desktop application, and what permissions does each role need?",
            "authentication": "How should users authenticate, if authentication is required?",
            "offline_support": "Which features must work offline, and how should data synchronise when connectivity returns?",
            "installation_updates": "How should users install the application and receive updates?",
            "integrations": "Which external systems or devices must the application integrate with?",
            "data_requirements": "What data should be stored locally versus remotely?",
        },
        "api_service": {
            "api_purpose": "What business capability should the API provide, and which applications or consumers will call it?",
            "endpoints": "Which API endpoints or operations are required, and what should each one do?",
            "authentication": "How should API clients authenticate and what authorisation rules apply?",
            "data_formats": "Which request and response formats should the API support (for example, JSON or XML)?",
            "integrations": "Which external services must the API connect to?",
            "rate_limits": "Are rate limits, quotas or throttling rules required?",
            "error_handling": "What error response format and input-validation rules should the API follow?",
            "data_requirements": "What data must the API store, retrieve or process?",
            "deployment_environment": "Where should the API be hosted and deployed?",
        },
        "browser_extension": {
            "target_browsers": "Which browsers and minimum versions must the extension support?",
            "features": "Which core tasks should the browser extension perform?",
            "extension_permissions": "Which browser permissions does the extension need, and why?",
            "browser_apis": "Which browser APIs or capabilities must the extension use?",
            "authentication": "Do users need to sign in, and how should authentication work?",
            "data_requirements": "What data should be stored locally or synchronised across devices?",
            "privacy_data": "What user data will be collected or processed, and how should it be protected?",
            "distribution": "How should the extension be distributed (for example, through browser extension stores)?",
        },
        "ai_chatbot": {
            "use_cases": "Which user problems and tasks should the chatbot handle?",
            "channels": "Where should users be able to access the chatbot (website, app, or messaging channel)?",
            "knowledge_sources": "Which approved documents, websites or knowledge bases may the chatbot use?",
            "conversation_flows": "Which conversation flows or tasks should the chatbot support?",
            "escalation": "When should the chatbot hand a conversation over to a human, and to whom?",
            "integrations": "Which external systems should the chatbot connect to?",
            "data_privacy": "What user data may be collected, how long may it be retained, and who can access it?",
            "response_boundaries": "Which topics must the chatbot avoid, and what should it do when it cannot answer reliably?",
            "analytics": "Which chatbot metrics or conversation reports are required?",
        },
        "general_software": {
            "software_purpose": "What problem should the software solve?",
            "user_roles": "Who will use the software, and what permissions does each role need?",
            "features": "Which core capabilities should the software provide?",
            "platform": "Where should the software run (web, desktop, mobile, or another environment)?",
            "integrations": "Which external systems must the software integrate with?",
            "data_requirements": "What data must the software store, process, or manage?",
            "inventory_units": "How should stock items be identified and measured (for example, SKU or barcode, and unit of measure)?",
            "low_stock_thresholds": "Who sets low-stock or reorder thresholds, and should alerts be generated when stock reaches them?",
            "stock_adjustments": "Who can adjust stock counts, and how should damaged, lost or corrected stock be recorded?",
            "inventory_audit_history": "Should the system keep a history of every stock movement and identify who made each change?",
            "inventory_reports": "Which inventory reports are required, and should they be viewable, downloadable or scheduled?",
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
    # Keep critical decisions first while preserving the original order within
    # each priority level for a predictable, readable client review.
    priority_order = {"high": 0, "medium": 1, "low": 2}
    questions.sort(
        key=lambda item: priority_order.get(
            str(item.get("priority", "medium")).casefold(), 1
        )
    )
    return questions



def sort_missing_fields_by_priority(missing_fields: list[dict]) -> list[dict]:
    """Sort unresolved decisions high-to-low, preserving order within each tier."""
    priority_order = {"high": 0, "medium": 1, "low": 2}
    return sorted(
        missing_fields or [],
        key=lambda item: priority_order.get(
            str(item.get("priority", "medium")).casefold(), 1
        ),
    )
