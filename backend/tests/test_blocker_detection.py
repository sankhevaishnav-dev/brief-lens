
from app.rules.blocker_detection import detect_critical_blockers


def test_detects_critical_missing_fields():
    missing_fields = [
        {
            "field": "deadline",
            "label": "Project deadline",
            "critical": True,
            "status": "TBC"
        },
        {
            "field": "budget",
            "label": "Project budget",
            "critical": False,
            "status": "TBC"
        }
    ]

    result = detect_critical_blockers(missing_fields)

    assert len(result) == 1
    assert result[0]["field"] == "deadline"
    assert result[0]["status"] == "Needs clarification"


def test_no_critical_blockers():
    missing_fields = [
        {
            "field": "budget",
            "label": "Project budget",
            "critical": False,
            "status": "TBC"
        }
    ]

    result = detect_critical_blockers(missing_fields)

    assert result == []
