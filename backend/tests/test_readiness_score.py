from app.rules.readiness_score import calculate_readiness_score


def test_readiness_score_uses_applicable_fields_and_marks_critical_gaps_blocked():
    checklist = {"fields": [
        {"field": "page_count", "label": "Number of pages", "critical": True},
        {"field": "features", "label": "Required website features", "critical": True},
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "budget", "label": "Project budget", "critical": False},
    ]}
    missing = [
        {"field": "Payment method", "priority": "high"},
        {"field": "Project budget", "priority": "medium"},
    ]

    result = calculate_readiness_score(
        checklist,
        missing,
        "Build a 4-page e-commerce portfolio website with a gallery and online orders.",
    )

    assert result == {
        "score": 50,
        "status": "Blocked",
        "resolved_fields": 2,
        "total_fields": 4,
        "unresolved_fields": ["Payment method", "Project budget"],
        "critical_unresolved": ["Payment method"],
    }


def test_readiness_score_excludes_non_applicable_conditional_fields():
    checklist = {"fields": [
        {"field": "page_count", "label": "Number of pages", "critical": True},
        {"field": "payment_method", "label": "Payment method", "critical": True},
        {"field": "delivery_pickup", "label": "Delivery or pickup options", "critical": False},
    ]}

    result = calculate_readiness_score(
        checklist,
        [],
        "Build a portfolio website.",
    )

    assert result["score"] == 100
    assert result["status"] == "Ready for review"
    assert result["total_fields"] == 1
    assert result["resolved_fields"] == 1


def test_readiness_score_marks_noncritical_gaps_as_needing_clarification():
    checklist = {"fields": [
        {"field": "page_count", "label": "Number of pages", "critical": True},
        {"field": "budget", "label": "Project budget", "critical": False},
    ]}

    result = calculate_readiness_score(
        checklist,
        [{"field": "Project budget", "priority": "medium"}],
        "Build a 5-page portfolio website.",
    )

    assert result["score"] == 50
    assert result["status"] == "Needs clarification"
    assert result["critical_unresolved"] == []
    assert result["unresolved_fields"] == ["Project budget"]


def test_readiness_score_handles_no_applicable_fields():
    result = calculate_readiness_score({"fields": []}, [], "Build a project.")

    assert result["score"] is None
    assert result["status"] == "Insufficient information"
    assert result["resolved_fields"] == 0
    assert result["total_fields"] == 0
    assert result["critical_unresolved"] == []
