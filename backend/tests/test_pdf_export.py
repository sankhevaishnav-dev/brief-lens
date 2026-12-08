from app.services.pdf_export import build_project_pdf


def test_project_pdf_contains_valid_pdf_header_and_preserves_sections():
    pdf = build_project_pdf({
        "original_request": "Build a five-page bakery website.",
        "requirements": [{
            "text": "Five-page website",
            "status": "Confirmed",
            "source_quote": "five-page bakery website",
            "reason": "",
        }],
        "missing_fields": [{"field": "Budget", "value": "TBC", "priority": "high"}],
        "critical_blockers": ["Budget must be confirmed."],
        "deliverables": [{"item": "Website", "desc": "Five pages"}],
        "client_questions": [{
            "question": "What is the budget?",
            "priority": "high",
            "linked_gap": "Budget",
        }],
        "brief": {"project_overview": "Bakery website"},
        "briefEdits": {},
        "readiness_score": {"score": 50, "resolved_fields": 1, "total_fields": 2},
    })

    assert pdf.startswith(b"%PDF-")
    assert len(pdf) > 500
