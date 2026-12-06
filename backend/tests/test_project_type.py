from app.rules.project_type import detect_project_type


def test_detects_website_requests():
    assert detect_project_type(
        "Build a website for my bakery with online orders."
    ) == "website"


def test_detects_mobile_app_requests():
    assert detect_project_type(
        "Create an Android app for booking appointments."
    ) == "mobile_app"


def test_detects_ios_mobile_app_requests():
    assert detect_project_type(
        "I need an iOS app for tracking expenses."
    ) == "mobile_app"


def test_defaults_general_software_for_non_website_software():
    assert detect_project_type(
        "Build an inventory management system for our warehouse."
    ) == "general_software"


def test_mobile_app_takes_precedence_when_request_also_mentions_website():
    assert detect_project_type(
        "Build an iPhone app and a website landing page for it."
    ) == "mobile_app"


def test_detection_is_case_insensitive():
    assert detect_project_type(
        "CREATE A MOBILE APPLICATION FOR ANDROID"
    ) == "mobile_app"
