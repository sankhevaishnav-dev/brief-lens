
from app.rules.gap_detection import detect_missing_fields


def test_detects_missing_fields():
    extracted_data = {
        "page_count": 5,
        "features": ["online ordering"]
    }

    checklist = {
        "fields": [
            {"field": "page_count", "label": "Number of pages", "critical": True},
            {"field": "features", "label": "Required features", "critical": True},
            {"field": "deadline", "label": "Project deadline", "critical": True}
        ]
    }

    result = detect_missing_fields(extracted_data, checklist)

    assert len(result) == 1
    assert result[0]["field"] == "deadline"
    assert result[0]["critical"] is True
    assert result[0]["status"] == "TBC"


def test_detects_empty_values():
    extracted_data = {
        "page_count": "",
        "features": []
    }

    checklist = {
        "fields": [
            {"field": "page_count", "label": "Number of pages"},
            {"field": "features", "label": "Required features"}
        ]
    }

    result = detect_missing_fields(extracted_data, checklist)

    assert len(result) == 2


def test_detects_none_values():
    extracted_data = {"page_count": None}
    checklist = {
        "fields": [
            {"field": "page_count", "label": "Number of pages"}
        ]
    }

    result = detect_missing_fields(extracted_data, checklist)

    assert len(result) == 1
    assert result[0]["field"] == "page_count"


def test_detects_whitespace_values():
    extracted_data = {"page_count": "   "}
    checklist = {
        "fields": [
            {"field": "page_count", "label": "Number of pages"}
        ]
    }

    result = detect_missing_fields(extracted_data, checklist)

    assert len(result) == 1


def test_detects_empty_dictionaries():
    extracted_data = {"features": {}}
    checklist = {
        "fields": [
            {"field": "features", "label": "Required features"}
        ]
    }

    result = detect_missing_fields(extracted_data, checklist)

    assert len(result) == 1

def test_non_critical_missing_field():
    extracted_data = {}

    checklist = {
        "fields": [
            {
                "field": "color_theme",
                "label": "Website color theme",
                "critical": False
            }
        ]
    }

    result = detect_missing_fields(extracted_data, checklist)

    assert len(result) == 1
    assert result[0]["critical"] is False

def test_missing_field_contains_correct_label():
    extracted_data = {}

    checklist = {
        "fields": [
            {
                "field": "deadline",
                "label": "Project deadline",
                "critical": True
            }
        ]
    }

    result = detect_missing_fields(extracted_data, checklist)

    assert result[0]["label"] == "Project deadline"