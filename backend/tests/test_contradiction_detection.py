from app.rules.contradiction_detection import detect_payment_policy_conflict


def test_detects_opposing_online_payment_instructions():
    request = (
        "The bakery website must accept online payments. "
        "Do not enable online payments at launch."
    )
    result = detect_payment_policy_conflict(request)

    assert result is not None
    assert result["field"] == "Payment method"
    assert "accept online payments" in result["positive_quote"].lower()
    assert "do not enable online payments" in result["negative_quote"].lower()
    assert "confirm" in result["question"].lower()


def test_detects_realistic_card_payment_launch_conflict():
    request = (
        "We need an ecommerce website for our clothing store. "
        "Customers must be able to pay online using cards. "
        "However, we do not want online payments enabled at launch. "
        "The website should support delivery and pickup. "
        "We need it completed by 15 January 2027. The budget is ₹80,000."
    )
    result = detect_payment_policy_conflict(request)

    assert result is not None
    assert result["field"] == "Payment method"
    assert result["positive_quote"] == "Customers must be able to pay online using cards."
    assert result["negative_quote"] == (
        "However, we do not want online payments enabled at launch."
    )
    assert "remain disabled" in result["question"]


def test_detects_conflict_when_negative_instruction_comes_first():
    request = (
        "Do not enable online payments at launch. "
        "Customers must be able to pay online using cards."
    )
    result = detect_payment_policy_conflict(request)

    assert result is not None
    assert result["positive_quote"].startswith("Customers must")
    assert result["negative_quote"].startswith("Do not enable")


def test_does_not_flag_a_single_payment_policy():
    assert detect_payment_policy_conflict(
        "The website should accept online payments."
    ) is None
    assert detect_payment_policy_conflict(
        "Do not enable online payments at launch."
    ) is None
    assert detect_payment_policy_conflict(
        "Customers must be able to pay online using cards."
    ) is None


def test_preserves_both_exact_source_sentences():
    request = (
        "We need an ecommerce website. Customers must be able to pay online using cards. "
        "However, we do not want online payments enabled at launch."
    )
    result = detect_payment_policy_conflict(request)

    assert result is not None
    assert result["positive_quote"] in request
    assert result["negative_quote"] in request


def test_payment_conflict_keeps_generated_brief_and_deliverables_unresolved():
    from app.services.ai_service import sanitize_payment_conflict_outputs

    result = {
        "project_details": {"payment_method": "Card payments disabled at launch"},
        "brief": {
            "project_overview": "Clothing ecommerce website with online card payments disabled at launch.",
            "objectives": "Deliver the store by 15 January 2027 within ₹80,000.",
            "scope": "Build the store with delivery, pickup and card payment integration that remains disabled at launch.",
        },
        "deliverables": [
            {
                "item": "Ecommerce Website",
                "desc": "Clothing store with delivery and pickup, plus a card payment gateway that remains disabled at launch.",
            }
        ],
    }

    sanitized = sanitize_payment_conflict_outputs(result)

    assert sanitized["project_details"]["payment_method"] == ""
    assert "payment policy TBC" in sanitized["brief"]["project_overview"]
    assert "15 January 2027" in sanitized["brief"]["objectives"]
    assert "payment policy TBC" in sanitized["brief"]["scope"]
    assert "payment policy TBC" in sanitized["deliverables"][0]["desc"]
    assert "disabled at launch" not in sanitized["brief"]["scope"]
    assert "disabled at launch" not in sanitized["deliverables"][0]["desc"]


def test_sanitizer_removes_direct_and_auxiliary_disabled_at_launch_wording():
    from app.services.ai_service import sanitize_payment_conflict_outputs

    result = {
        "brief": {
            "project_overview": (
                "Store setup where online card payments are disabled at launch."
            ),
            "scope": (
                "Include a card payment gateway that remains disabled at launch."
            ),
        },
        "deliverables": [
            {
                "item": "Store",
                "desc": "Online payments disabled at launch.",
            }
        ],
    }

    sanitized = sanitize_payment_conflict_outputs(result)

    for value in (
        sanitized["brief"]["project_overview"],
        sanitized["brief"]["scope"],
        sanitized["deliverables"][0]["desc"],
    ):
        assert "payment policy TBC" in value
        assert "disabled at launch" not in value



def test_sanitizer_removes_payment_launch_qualifiers_and_does_not_mark_them_excluded():
    from app.services.ai_service import sanitize_payment_conflict_outputs

    result = {
        "brief": {
            "scope": (
                "Ecommerce website development featuring clothing store catalog, "
                "delivery and pickup support, and payment policy TBC (disabled at launch)."
            ),
            "exclusions": "payment policy TBC enabled at launch",
        },
        "deliverables": [
            {
                "item": "Ecommerce Website",
                "desc": "Clothing store with payment policy TBC (disabled at launch).",
            }
        ],
    }

    sanitized = sanitize_payment_conflict_outputs(result)

    assert sanitized["brief"]["scope"].endswith("payment policy TBC.")
    assert sanitized["brief"]["exclusions"] == "TBC"
    assert sanitized["deliverables"][0]["desc"].endswith("payment policy TBC.")
    for value in (
        sanitized["brief"]["scope"],
        sanitized["brief"]["exclusions"],
        sanitized["deliverables"][0]["desc"],
    ):
        assert "enabled at launch" not in value
        assert "disabled at launch" not in value
