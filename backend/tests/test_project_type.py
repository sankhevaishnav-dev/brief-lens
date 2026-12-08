import pytest

from app.rules.project_type import detect_project_type


@pytest.mark.parametrize(
    "project_request",
    [
        "Build a website for my bakery with a contact form.",
        "Develop a web application for managing staff.",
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


def test_inventory_management_uses_dedicated_template():
    assert detect_project_type("Build an inventory management system for our warehouse.") == "inventory_management"


def test_device_inventory_software_without_inventory_management_domain_uses_general_template():
    assert detect_project_type("Build software to manage Android device inventory.") == "general_software"


@pytest.mark.parametrize(
    ("request", "expected"),
    [
        ("Create an e-commerce website for selling handmade products.", "ecommerce"),
        ("Build a bakery website with online orders.", "ecommerce"),
        ("Build a restaurant table booking and reservation website.", "restaurant_booking"),
        ("Create a fitness class booking platform.", "fitness_booking"),
        ("Build an analytics dashboard for sales KPIs.", "dashboard"),
        ("Develop a REST API for customer records.", "api"),
        ("Create a customer portal for account management.", "portal"),
        ("Build a Windows desktop application for invoicing.", "desktop_app"),
    ],
)
def test_detects_domain_specific_templates(request, expected):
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
