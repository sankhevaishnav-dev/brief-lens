from app.services import pdf_export


def test_pdf_includes_flat_reconciliation_answers(monkeypatch):
    captured = {}

    class FakeDocument:
        def __init__(self, output, **kwargs):
            pass

        def build(self, story):
            captured["story"] = story

    monkeypatch.setattr(pdf_export, "SimpleDocTemplate", FakeDocument)

    pdf_export.build_project_pdf({
        "original_request": "Build a bakery website",
        "client_responses": [
            {
                "linked_gap": "Number of pages",
                "question": "How many pages?",
                "answer": "Five pages",
                "field": "number_of_pages",
                "before": "TBC",
                "after": "Five pages",
            }
        ],
    })

    rendered_text = "\\n".join(
        getattr(item, "text", "") for item in captured["story"]
    )
    assert "Five pages" in rendered_text
    assert "number_of_pages" in rendered_text


def test_pdf_keeps_support_for_grouped_legacy_client_answers(monkeypatch):
    captured = {}

    class FakeDocument:
        def __init__(self, output, **kwargs):
            pass

        def build(self, story):
            captured["story"] = story

    monkeypatch.setattr(pdf_export, "SimpleDocTemplate", FakeDocument)

    pdf_export.build_project_pdf({
        "original_request": "Build a bakery website",
        "client_responses": [
            {
                "answers": [
                    {"field": "Budget", "answer": "$2,000", "status": "confirmed"}
                ]
            }
        ],
    })

    rendered_text = "\\n".join(
        getattr(item, "text", "") for item in captured["story"]
    )
    assert "Budget" in rendered_text
    assert "$2,000" in rendered_text


def test_build_project_pdf_returns_a_real_pdf_with_latest_saved_content():
    pdf_bytes = pdf_export.build_project_pdf({
        "original_request": "Build a bakery website with five pages.",
        "requirements": [
            {
                "text": "Five pages",
                "status": "Confirmed",
                "source_quote": "with five pages",
            }
        ],
        "missing_fields": [],
        "deliverables": [],
        "client_questions": [],
        "brief": {"number_of_pages": "Five pages"},
        "client_responses": [
            {
                "linked_gap": "Number of pages",
                "question": "How many pages?",
                "answer": "Five pages",
                "field": "number_of_pages",
                "before": "TBC",
                "after": "Five pages",
            }
        ],
    })

    assert pdf_bytes.startswith(b"%PDF-")
    assert b"%%EOF" in pdf_bytes[-32:]
    assert len(pdf_bytes) > 500
