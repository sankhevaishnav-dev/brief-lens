import pytest

from app.rules.project_type import detect_project_type


@pytest.mark.parametrize(
    "request",
    [
        "Build a website for my bakery with online orders.",
        "Develop a web application for managing staff.",
        "Create an e-commerce website for selling handmade products.",
        "Build a browser-based platform for managing customer bookings.",
    ],
)
def test_detects_website_requests(request):
    assert detect_project_type(request) == "website"


@pytest.mark.parametrize(
    "request",
    [
        "Create an Android app for booking appointments.",
        "I need an iOS app for tracking expenses.",
        "Build a native iOS application for field workers.",
        "Create a smartphone application for delivery drivers.",
        "Build a tablet application for warehouse staff.",
    ],
)
def test_detects_mobile_app_requests(request):
    assert detect_project_type(request) == "mobile_app"


@pytest.mark.parametrize(
    "request",
    [
        "Build an inventory management system for our warehouse.",
        "Build software to manage Android device inventory.",
        "Create a website explaining Android security.",
    ],
)
def test_defaults_to_general_software_when_no_product_platform_is_named(request):
    expected = "website" if "website" in request.casefold() else "general_software"
    assert detect_project_type(request) == expected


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
