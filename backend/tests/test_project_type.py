import pytest

from app.rules.project_type import detect_project_type, validate_project_checklist
from app.services.ai_service import load_project_checklist


@pytest.mark.parametrize(
    "project_request",
    [
        "Build a website for my bakery with a contact form.",
        "Develop a web application for managing staff.",
        "Build a browser-based platform for managing customer bookings.",
        "Build a bakery website with online orders.",
        "Create an e-commerce website for selling handmade products.",
    ],
)
def test_detects_website_requests(project_request):
    assert detect_project_type(project_request) == "website"


@pytest.mark.parametrize(
    "project_request",
    [
        "Create an Android app for booking appointments.",
        "I need an iOS app for tracking expenses.",
        "Build a native iOS application for field workers.",
    ],
)
def test_detects_mobile_app_requests(project_request):
    assert detect_project_type(project_request) == "mobile_app"


def test_unclassified_software_uses_general_template():
    assert detect_project_type("Build software to manage Android device inventory.") == "general_software"


def test_mobile_app_takes_precedence_when_request_also_mentions_website():
    assert detect_project_type("Build an iPhone app and a website landing page for it.") == "mobile_app"


def test_detection_is_case_insensitive():
    assert detect_project_type("CREATE A MOBILE APPLICATION FOR ANDROID") == "mobile_app"


def test_all_round_two_templates_load_and_validate():
    for project_type in ["website", "mobile_app", "general_software"]:
        checklist = load_project_checklist(project_type)
        assert checklist["project_type"] == project_type
        assert checklist["fields"]


def test_checklist_validation_rejects_duplicate_field_names():
    checklist = {
        "project_type": "website",
        "fields": [
            {"field": "deadline", "label": "Deadline", "critical": True},
            {"field": "deadline", "label": "Second deadline", "critical": False},
        ],
    }
    with pytest.raises(ValueError, match="Duplicate"):
        validate_project_checklist(checklist, "website")


def test_checklist_validation_rejects_wrong_type_and_missing_critical_flag():
    with pytest.raises(ValueError, match="does not match"):
        validate_project_checklist(
            {"project_type": "website", "fields": [{"field": "x", "label": "X", "critical": True}]},
            "api",
        )
    with pytest.raises(ValueError, match="boolean"):
        validate_project_checklist(
            {"project_type": "api", "fields": [{"field": "x", "label": "X"}]},
            "api",
        )
