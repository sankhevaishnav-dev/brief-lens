def _normalize(value: str) -> str:
    return " ".join(str(value).strip().casefold().split())


def canonical_gap(value: str) -> str:
    """Map alternate AI/checklist labels to one stable requirement key."""
    label = _normalize(value).replace("_", " ")
    if label in {"payment method", "payment"}:
        return "payment"
    if label in {"fulfillment", "fulfilment"}:
        return "fulfillment"
    if label in {"reservation slots", "reservation slot"}:
        return "reservation_slots"
    if label in {"party size", "maximum party size"}:
        return "party_size"
    if label in {"availability rules", "table availability"}:
        return "availability_rules"
    if label in {"booking window"}:
        return "booking_window"
    if label in {"cancellation policy"}:
        return "booking_cancellation"
    if label in {"shipping regions"}:
        return "shipping_regions"
    if label in {"data sources", "data source"}:
        return "data_sources"
    if label in {"data quality"}:
        return "data_quality"
    if "class capacity" in label or "booking limit" in label:
        return "class_capacity"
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
        "ecommerce": {
            "product_catalog": "What products, variants and catalogue attributes must customers be able to browse?",
            "payment": "Which payment methods should be available at launch, and should guest checkout be supported?",
            "fulfillment": "Will orders be delivered, shipped, collected in store, or handled through more than one method?",
            "tax_rules": "Which tax jurisdictions, rates and invoice rules must checkout support?",
            "inventory_sync": "Should stock levels sync with an existing inventory, POS or warehouse system?",
            "customer_accounts": "Should customers check out as guests, create accounts, or both?",
            "returns_policy": "What return, refund and cancellation rules should the store apply?",
            "shipping_regions": "Which delivery regions and shipping charges should be supported?",
            "delivery": "Which delivery, pickup or shipping methods and charges should be supported?",
        },
        "restaurant_booking": {
            "reservation_slots": "What opening hours, booking durations and reservation slots should be available?",
            "party_size": "What minimum and maximum party sizes can a customer reserve?",
            "availability_rules": "How should tables, capacity, overlapping bookings and unavailable dates be handled?",
            "booking_details": "What customer details are required, and how should a reservation be confirmed?",
            "booking_cancellation": "What are the cancellation, late-arrival and no-show rules?",
            "notifications": "Should confirmations and reminders be sent by email, SMS or another channel?",
            "deposit_policy": "Are deposits or prepayments required for any reservation types?",
            "staff_controls": "Which staff roles can create, change, confirm or cancel bookings?",
        },
        "fitness_booking": {
            "class_schedule_details": "Who manages the class timetable, recurrence, duration and time zone?",
            "class_capacity": "How many participants can join each class, and should waitlists be supported?",
            "booking_window": "When should bookings open and close relative to each class?",
            "booking_cancellation": "What are the cancellation cutoff, late-cancellation and no-show rules?",
            "membership_rules": "Do members use subscriptions, class credits, passes or pay-per-class bookings?",
            "instructor_roles": "What can instructors and administrators manage?",
            "notification_channels": "Should members receive push, email or SMS booking reminders?",
        },
        "inventory_management": {
            "product_identifiers": "Should items use SKUs, barcodes, serial numbers or another identifier?",
            "inventory_units": "Which units of measure and product variants must be supported?",
            "warehouse_locations": "How many warehouses, storage locations and bins should be tracked?",
            "stock_levels": "How are opening stock, incoming stock and outgoing stock recorded?",
            "low_stock_thresholds": "Who sets reorder thresholds and who receives low-stock alerts?",
            "stock_adjustments": "Who can correct stock counts and how are reasons recorded?",
            "inventory_audit_history": "Which stock movements must be auditable, and which user details are retained?",
            "inventory_reports": "Which stock reports are required and how often should they be generated?",
        },
        "dashboard": {
            "kpis": "Which business metrics and KPIs should appear, and how are they calculated?",
            "data_sources": "Which source systems provide the data, and who owns access to them?",
            "refresh_frequency": "How frequently must dashboard data refresh, and what delay is acceptable?",
            "filters": "Which date ranges, segments and drill-down filters are required?",
            "visualizations": "Which charts or visual formats best represent each metric?",
            "exports": "Should users export reports, and which formats are required?",
            "data_quality": "How should missing, delayed or inconsistent source data be displayed?",
        },
        "api": {
            "api_consumers": "Which applications or teams will consume this API and for what use cases?",
            "endpoints": "Which resources, endpoints and operations must the API expose?",
            "data_contracts": "What request and response schemas, validation rules and examples are required?",
            "authentication": "How will API consumers authenticate and what permissions apply?",
            "rate_limits": "What rate limits, quotas and burst behaviour should be enforced?",
            "error_handling": "Which error codes and retry behaviour should clients expect?",
            "versioning": "How should API versions and breaking changes be managed?",
            "documentation": "What API reference, examples and onboarding documentation are required?",
            "hosting": "Which environments and hosting constraints must the API support?",
        },
        "portal": {
            "user_roles": "Which user groups will access the portal and what can each role do?",
            "permissions": "Which records and actions should each role be allowed to view or change?",
            "workflows": "What end-to-end tasks should each user group complete in the portal?",
            "authentication": "How should users sign in, recover accounts and manage sessions?",
            "data_requirements": "Which records, files and documents must the portal store?",
            "notifications": "Which events should trigger email or in-app notifications?",
            "audit_history": "Which user actions must be recorded for audit and support?",
            "platform": "Which browsers, devices and accessibility requirements must be supported?",
        },
        "desktop_app": {
            "operating_systems": "Which operating systems and minimum versions must be supported?",
            "distribution": "How should the application be installed, signed and distributed?",
            "offline_support": "Which features must work offline and how should data synchronise later?",
            "data_storage": "Which data stays on the device and which data syncs to a server?",
            "updates": "How should application updates, rollback and release notifications work?",
            "security": "What local data protection, permissions and device restrictions are required?",
        },
    }
    templates = {**common_templates, **project_templates.get(project_type, {})}
    fallback_label = str(gap).replace("_", " ")
    return templates.get(label, f"What are the requirements for {fallback_label}? Please provide the expected details.")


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
