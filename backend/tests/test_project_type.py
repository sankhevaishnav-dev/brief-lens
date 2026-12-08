import pytest

from app.rules.project_type import detect_project_type


@pytest.mark.parametrize(
    "project_request",
    [
        "Build a website for my bakery with online orders.",
        "Create an e-commerce website for selling handmade products.",
        "Build a browser-based platform for managing customer bookings.",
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
        "Create a smartphone application for delivery drivers.",
        "Build a tablet application for warehouse staff.",
    ],
)
def test_detects_mobile_app_requests(project_request):
    assert detect_project_type(project_request) == "mobile_app"


@pytest.mark.parametrize(
    "project_request",
    [
        "Build an inventory management system for our warehouse.",
        "Build software to manage Android device inventory.",
    ],
)
def test_defaults_to_general_software_without_a_product_platform(project_request):
    assert detect_project_type(project_request) == "general_software"


def test_mobile_app_takes_precedence_when_request_also_mentions_website():
    assert detect_project_type(
        "Build an iPhone app and a website landing page for it."
    ) == "mobile_app"


def test_mobile_app_takes_precedence_over_web_application():
    assert detect_project_type(
        "Build an Android app and a web application for administrators."
    ) == "mobile_app"


def test_detection_is_case_insensitive():
    assert detect_project_type(
        "CREATE A MOBILE APPLICATION FOR ANDROID"
    ) == "mobile_app"


@pytest.mark.parametrize(
    "project_request, expected",
    [
        ("Create a logo design and brand identity for a bakery.", "graphic_design"),
        ("We need graphic design for a new visual identity.", "graphic_design"),
        ("Write five blog articles and website copy.", "content_writing"),
        ("Prepare technical writing and product documentation.", "content_writing"),
        ("Plan a social media campaign for our launch.", "marketing_campaign"),
        ("Create an SEO campaign for a local business.", "marketing_campaign"),
    ],
)
def test_detects_additional_project_types(project_request, expected):
    assert detect_project_type(project_request) == expected


def test_web_application_for_task_management_uses_general_software_checklist():
    assert detect_project_type(
        "Build a task management web application with task creation and assignment."
    ) == "general_software"


def test_explicit_website_word_still_uses_website_checklist():
    assert detect_project_type(
        "Build a website for a task management product."
    ) == "website"
