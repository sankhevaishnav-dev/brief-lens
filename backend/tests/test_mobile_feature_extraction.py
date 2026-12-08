from app.rules.requirement_normalization import extract_explicit_mobile_app_features


def test_extracts_attendance_and_exam_schedule_features_with_exact_quotes():
    request = "Build a mobile app for students to track attendance and exam schedules."
    result = extract_explicit_mobile_app_features(request)

    assert [item["text"] for item in result] == [
        "Attendance tracking",
        "Exam schedule tracking",
    ]
    assert [item["source_quote"] for item in result] == [
        "track attendance",
        "exam schedules",
    ]
    assert all(item["status"] == "Confirmed" for item in result)
    assert all(item["verification_status"] == "quote_found" for item in result)


def test_does_not_invent_mobile_features_when_none_are_stated():
    request = "Build a mobile app for students."
    assert extract_explicit_mobile_app_features(request) == []


def test_mobile_feature_extraction_deduplicates_repeated_capabilities():
    request = "Build an app to track attendance and attendance tracking."
    result = extract_explicit_mobile_app_features(request)
    assert [item["text"] for item in result] == ["Attendance tracking"]
