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


def test_preserves_valid_existing_question_for_missing_field():
    questions = [{"question": "Who is the target audience?", "priority": "medium", "linked_gap": "Target audience"}]
    result = generate_questions_for_blockers(
        [{"field": "Target audience", "value": "TBC", "priority": "medium"}], [], questions,
    )
    assert len(result) == 1
    assert result[0]["question"] == "Who is the target audience?"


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



def test_preserves_relevant_ai_question_and_uses_final_gap_priority():
    result = generate_questions_for_blockers(
        [{"field": "Project deadline", "priority": "high"}],
        [],
        [{
            "question": "What date should the project be ready for?",
            "priority": "low",
            "linked_gap": "Timeline",
        }],
    )
    assert result == [{
        "question": "What date should the project be ready for?",
        "priority": "high",
        "linked_gap": "Project deadline",
    }]


def test_discards_orphan_ai_questions_without_a_matching_missing_field():
    result = generate_questions_for_blockers(
        [{"field": "Project deadline", "priority": "high"}],
        [],
        [
            {"question": "What date?", "priority": "high", "linked_gap": "Project deadline"},
            {"question": "Which payment provider?", "priority": "high", "linked_gap": "Payment method"},
        ],
    )
    assert len(result) == 1
    assert result[0]["linked_gap"] == "Project deadline"


def test_deduplicates_ai_questions_by_canonical_gap():
    result = generate_questions_for_blockers(
        [{"field": "Project deadline", "priority": "high"}],
        [],
        [
            {"question": "What is the deadline?", "priority": "high", "linked_gap": "Project deadline"},
            {"question": "When is launch?", "priority": "high", "linked_gap": "Launch date"},
        ],
    )
    assert len(result) == 1
    assert result[0]["question"] == "What is the deadline?"


def test_generates_mobile_platform_question():
    result = generate_questions_for_blockers(
        [{"field": "Target platforms (iOS/Android)", "priority": "high"}],
        [],
        [],
        project_type="mobile_app",
    )
    assert len(result) == 1
    assert result[0]["question"] == "Should the app support iOS, Android, or both?"


def test_generates_general_software_data_question():
    result = generate_questions_for_blockers(
        [{"field": "Data and storage requirements", "priority": "medium"}],
        [],
        [],
        project_type="general_software",
    )
    assert len(result) == 1
    assert "store, process, or manage" in result[0]["question"]


def test_replaces_compound_ai_question_with_one_question_per_gap():
    result = generate_questions_for_blockers(
        [
            {"field": "Number of pages", "priority": "high"},
            {"field": "Required website features", "priority": "high"},
        ],
        [],
        [{
            "question": "How many pages and what features should the website include?",
            "priority": "high",
            "linked_gap": "Number of pages",
        }],
        project_type="website",
    )
    assert result == [
        {
            "question": "How many pages should the website include?",
            "priority": "high",
            "linked_gap": "Number of pages",
        },
        {
            "question": "Which features should the website include?",
            "priority": "high",
            "linked_gap": "Required website features",
        },
    ]


def test_does_not_retain_question_linked_to_wrong_topic():
    result = generate_questions_for_blockers(
        [
            {"field": "Number of pages", "priority": "high"},
            {"field": "Required website features", "priority": "high"},
        ],
        [],
        [{
            "question": "Which features should the website include?",
            "priority": "high",
            "linked_gap": "Number of pages",
        }],
        project_type="website",
    )
    assert result[0]["question"] == "How many pages should the website include?"


def test_payment_conflict_question_resolves_launch_policy():
    result = generate_questions_for_blockers(
        [{"field": "Payment method", "value": "TBC", "priority": "high"}],
        ["Conflicting online-payment instructions"],
        [],
        project_type="website",
    )
    assert result == [{
        "question": "Should online payments be enabled at launch, or should customers place orders and pay on delivery? Please confirm the launch payment policy.",
        "priority": "high",
        "linked_gap": "Payment method",
    }]


def test_generates_fitness_class_domain_questions():
    fields = [
        "Fitness class capacity and booking limits",
        "Booking and cancellation rules",
        "Class schedule and time-zone details",
        "Booking notification channels",
    ]
    result = generate_questions_for_blockers(
        [{"field": field, "priority": "medium"} for field in fields],
        [], [], project_type="mobile_app",
    )
    questions = [item["question"].casefold() for item in result]
    assert len(questions) == 4
    assert any("participants" in question and "waitlist" in question for question in questions)
    assert any("cancellation" in question and "no-show" in question for question in questions)
    assert any("time zone" in question and "schedules" in question for question in questions)
    assert any("push notification" in question and "sms" in question for question in questions)


def test_generates_warehouse_inventory_domain_questions():
    fields = [
        "Inventory units and item identifiers",
        "Low-stock thresholds and alert rules",
        "Stock adjustment and correction rules",
        "Inventory movement and audit history",
        "Inventory report formats and frequency",
    ]
    result = generate_questions_for_blockers(
        [{"field": field, "priority": "medium"} for field in fields],
        [], [], project_type="general_software",
    )
    questions = [item["question"].casefold() for item in result]
    assert len(questions) == 5
    assert any("sku" in question and "unit of measure" in question for question in questions)
    assert any("reorder thresholds" in question and "alerts" in question for question in questions)
    assert any("damaged" in question and "adjust stock" in question for question in questions)
    assert any("stock movement" in question and "who made" in question for question in questions)
    assert any("downloadable" in question and "scheduled" in question for question in questions)


def test_sorts_questions_by_priority_and_preserves_order_within_priority():
    result = generate_questions_for_blockers(
        [
            {"field": "Project budget", "priority": "medium"},
            {"field": "Target platform", "priority": "high"},
            {"field": "Required integrations", "priority": "medium"},
            {"field": "Definition of project completion", "priority": "high"},
            {"field": "Data and storage requirements", "priority": "low"},
        ],
        [],
        [],
        project_type="general_software",
    )

    assert [item["priority"] for item in result] == [
        "high", "high", "medium", "medium", "low"
    ]
    assert [item["linked_gap"] for item in result] == [
        "Target platform",
        "Definition of project completion",
        "Project budget",
        "Required integrations",
        "Data and storage requirements",
    ]


def test_sorts_open_decisions_by_priority_and_preserves_ties():
    from app.rules.question_generation import sort_missing_fields_by_priority

    fields = [
        {"field": "Budget", "priority": "medium"},
        {"field": "Platform", "priority": "high"},
        {"field": "Integrations", "priority": "medium"},
        {"field": "Completion criteria", "priority": "high"},
        {"field": "Optional detail", "priority": "low"},
    ]

    result = sort_missing_fields_by_priority(fields)

    assert [item["field"] for item in result] == [
        "Platform", "Completion criteria", "Budget", "Integrations", "Optional detail"
    ]



def test_generates_ecommerce_payment_and_fulfillment_questions():
    result = generate_questions_for_blockers(
        [
            {"field": "payment_method", "priority": "high"},
            {"field": "fulfillment", "priority": "high"},
        ],
        [], [], project_type="ecommerce",
    )
    assert len(result) == 2
    assert any("payment methods" in item["question"] for item in result)
    assert any("delivered" in item["question"] and "collected" in item["question"] for item in result)


def test_generates_restaurant_reservation_and_party_size_questions():
    result = generate_questions_for_blockers(
        [
            {"field": "reservation_slots", "priority": "high"},
            {"field": "party_size", "priority": "high"},
        ],
        [], [], project_type="restaurant_booking",
    )
    assert len(result) == 2
    assert any("reservation slots" in item["question"] for item in result)
    assert any("party sizes" in item["question"] for item in result)


def test_generates_dashboard_kpi_and_data_source_questions():
    result = generate_questions_for_blockers(
        [
            {"field": "kpis", "priority": "high"},
            {"field": "data_sources", "priority": "high"},
        ],
        [], [], project_type="dashboard",
    )
    assert len(result) == 2
    assert any("KPIs" in item["question"] for item in result)
    assert any("source systems" in item["question"] for item in result)
