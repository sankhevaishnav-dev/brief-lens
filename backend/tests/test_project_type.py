import pytest

from app.rules.project_type import detect_project_type


@pytest.mark.parametrize(
    "project_request",
    [
        "Build a website for my bakery with online orders.",
        "Develop a web application for managing staff.",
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
    ("project_request", "expected"),
    [
        ("Build a Windows desktop application for managing invoices.", "desktop_app"),
        ("Create a macOS desktop app for photo editing.", "desktop_app"),
        ("Develop a REST API for a delivery platform.", "api_service"),
        ("Build a GraphQL API backend for the mobile product.", "api_service"),
        ("Create a Chrome browser extension to save research links.", "browser_extension"),
        ("Develop a Firefox extension for tab management.", "browser_extension"),
        ("Build an AI chatbot for customer support.", "ai_chatbot"),
        ("Create a conversational AI assistant for answering product questions.", "ai_chatbot"),
    ],
)
def test_detects_additional_project_types(project_request, expected):
    assert detect_project_type(project_request) == expected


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


def test_explicit_extension_takes_precedence_over_website_language():
    assert detect_project_type(
        "Build a Chrome extension with a settings website."
    ) == "browser_extension"


def test_explicit_chatbot_takes_precedence_over_website_language():
    assert detect_project_type(
        "Build an AI chatbot embedded in our website."
    ) == "ai_chatbot"


def test_detection_is_case_insensitive():
    assert detect_project_type(
        "CREATE A MOBILE APPLICATION FOR ANDROID"
    ) == "mobile_app"
