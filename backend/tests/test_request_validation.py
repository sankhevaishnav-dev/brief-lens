from app.routes.briefs import PROJECT_TERMS


def test_accepts_inventory_management_system_requests():
    assert PROJECT_TERMS.search("I need an inventory management system for our warehouse.")


def test_accepts_automation_and_workflow_requests():
    assert PROJECT_TERMS.search("We need to automate our employee onboarding workflow.")


def test_still_rejects_unrelated_messages():
    assert PROJECT_TERMS.search("What is the weather like today?") is None
