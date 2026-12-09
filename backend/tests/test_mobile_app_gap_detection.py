from app.rules.gap_detection import detect_missing_fields
from app.rules.question_generation import canonical_gap


MOBILE_REQUEST = (
    "Build a mobile application for a fitness coaching business. "
    "Users should be able to register and log in. "
    "They should view workout plans and track their daily progress. "
    "The coach should be able to create and update workout plans. "
    "The app should launch by 1 August 2027."
)

MOBILE_CHECKLIST = {
    "fields": [
        {"field": "platforms", "label": "Target platforms (iOS/Android)", "critical": True},
        {"field": "features", "label": "Core app features", "critical": True},
        {"field": "user_roles", "label": "Role permissions and access levels", "critical": True},
        {"field": "deadline", "label": "Project deadline", "critical": True},
    ]
}


def test_mobile_request_does_not_repeat_explicit_features_or_launch_deadline():
    missing = detect_missing_fields(
        {
            "platforms": "",
            "features": "",
            "user_roles": "Users and coach",
            "deadline": "",
        },
        MOBILE_CHECKLIST,
        MOBILE_REQUEST,
    )

    missing_fields = {item["field"] for item in missing}

    assert "features" not in missing_fields
    assert "deadline" not in missing_fields
    assert "platforms" in missing_fields
    assert "user_roles" in missing_fields


def test_mobile_roles_gap_is_about_permissions_not_role_existence():
    missing = detect_missing_fields(
        {
            "platforms": "iOS and Android",
            "features": "Registration, login, workout plans, daily progress",
            "user_roles": "Users and coach",
            "deadline": "1 August 2027",
        },
        MOBILE_CHECKLIST,
        MOBILE_REQUEST,
    )

    roles_gap = next(item for item in missing if item["field"] == "user_roles")
    assert roles_gap["label"] == "Role permissions and access levels"


def test_explicit_role_permissions_close_mobile_roles_gap():
    request = MOBILE_REQUEST + " Only coaches can create or update plans; users can view plans and track progress."
    missing = detect_missing_fields(
        {"user_roles": "Coach and user permissions defined"},
        {"fields": [MOBILE_CHECKLIST["fields"][2]]},
        request,
    )

    assert missing == []


def test_role_permissions_label_merges_with_user_roles_ai_gap():
    assert canonical_gap("Role permissions and access levels") == "user_roles"
