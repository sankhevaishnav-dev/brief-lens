
import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

from app.schemas.brief import BriefAnalysisResponse
from app.validator.quote_verifier import verify_requirement_quotes
from app.rules.gap_detection import detect_missing_fields
from app.rules.vague_terms import detect_vague_terms
from app.rules.blocker_detection import detect_critical_blockers
from app.rules.question_generation import generate_questions_for_blockers

load_dotenv()


def load_website_checklist() -> dict:
    checklist_path = (
        Path(__file__).resolve().parent.parent
        / "checklists"
        / "website.json"
    )

    with checklist_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def analyze_with_ai(original_text: str) -> dict:
    """Analyse a client request using Gemini and return structured data."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
Analyze the following client request and return ONLY valid JSON.

The JSON MUST follow this exact structure:

{{
    "original_request": "{original_text}",
    "requirements": [
        {{
            "text": "Requirement description",
            "status": "Confirmed",
            "source_quote": "Exact words copied from the request",
            "verification_status": "quote_found",
            "reason": ""
        }}
    ],
    "missing_fields": [
        {{
            "field": "Missing information",
            "value": "TBC",
            "priority": "high"
        }}
    ],
    "critical_blockers": [],
    "deliverables": [
        {{
            "item": "Deliverable name",
            "desc": "Description of the deliverable"
        }}
    ],
    "client_questions": [
        {{
            "question": "Question for the client",
            "priority": "high",
            "linked_gap": "Related missing information"
        }}
    ],
    "project_details": {{
        "page_count": "",
        "features": "",
        "deadline": "",
        "payment_method": "",
        "delivery_pickup": "",
        "content_owner": "",
        "budget": "",
        "acceptance_criteria": ""
    }},
    "brief": {{
        "project_overview": "",
        "objectives": "",
        "target_audience": "",
        "scope": "",
        "timeline": "",
        "budget": ""
    }}
}}

IMPORTANT RULES:
- Use exactly these field names.
- Do not add extra top-level fields.
- Every requirement must contain all five specified fields.
- A requirement can be "Confirmed" only when clearly specified.
- Every Confirmed requirement must have an exact source quote.
- Subjective terms such as "modern", "beautiful", "user-friendly",
  and "professional" must be marked "Unclear".
- Vague deadlines such as "soon" or "as early as possible"
  must be marked "Unclear".
- Explain unclear requirements in the reason field.
- Never invent missing information. Use "TBC".
- Allowed priority values are high, medium, and low.
- Return valid JSON only.
- The brief must use only explicitly confirmed information.
- Do not invent the target audience, objectives, scope, or features.
- Do not present Unclear requirements as confirmed facts.
- If a detail is not provided, return an empty string in project_details.
- Preserve negative requirements, such as "no online payments".
- Every project_details value must be a string.
- Every deliverable must be an object with item and desc fields.
- critical_blockers must be a list of strings.

CLIENT REQUEST:
{original_text}
"""

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=os.getenv(
                    "GEMINI_MODEL",
                    "gemini-3.5-flash-lite"
                ),
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            break

        except errors.ServerError as e:
            status_code = getattr(e, "code", None)

            if status_code not in (429, 500, 502, 503, 504):
                raise

            if attempt == 2:
                raise

            wait_time = 2 ** (attempt + 1)

            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

    if not response or not response.text:
        raise ValueError("Gemini returned an empty response.")

    # Validate Gemini's response against the Pydantic schema.
    result = BriefAnalysisResponse.model_validate_json(response.text)
    result_data = result.model_dump()

    # Always preserve the exact original client request.
    result_data["original_request"] = original_text

    # 1. Verify every AI-generated requirement quote.
    result_data["requirements"] = verify_requirement_quotes(
        original_text,
        result_data["requirements"]
    )

    # 2. Load the deterministic website checklist.
    checklist = load_website_checklist()

    # 3. Detect missing project details.
    checklist_missing = detect_missing_fields(
        result_data["project_details"],
        checklist
    )

    # Build a mapping between checklist field names and labels.
    checklist_lookup = {}

    for field in checklist.get("fields", []):
        key = field["field"].casefold()
        label = field.get("label", field["field"])

        details = {
            "label": label,
            "critical": field.get("critical", False)
        }

        checklist_lookup[key] = details
        checklist_lookup[label.casefold()] = details

    # 4. Normalize AI-generated missing fields.
    existing_fields = set()

    for item in result_data["missing_fields"]:
        field_name = str(
            item.get("field", "")
        ).strip().casefold()

        if field_name in checklist_lookup:
            details = checklist_lookup[field_name]

            item["field"] = details["label"]
            item["priority"] = (
                "high" if details["critical"] else "medium"
            )

        existing_fields.add(
            item["field"].strip().casefold()
        )

    # 5. Merge deterministic checklist gaps.
    for item in checklist_missing:
        label = item["label"]

        if label.casefold() not in existing_fields:
            result_data["missing_fields"].append({
                "field": label,
                "value": "TBC",
                "priority": (
                    "high" if item["critical"] else "medium"
                )
            })

            existing_fields.add(label.casefold())

    # 6. Detect vague terms in the original client request.
    vague_results = detect_vague_terms(original_text)

    for vague_item in vague_results:
        quote = vague_item["source_quote"]

        matching_requirement = None

        for requirement in result_data["requirements"]:
            existing_quote = requirement.get("source_quote", "")

            if existing_quote.casefold() == quote.casefold():
                matching_requirement = requirement
                break

        if matching_requirement:
            # A vague phrase cannot remain Confirmed.
            matching_requirement["status"] = "Unclear"
            matching_requirement["reason"] = vague_item["reason"]

        else:
            # Add the vague phrase as a separate Unclear requirement.
            result_data["requirements"].append({
                "text": f"Vague wording: {quote}",
                "status": "Unclear",
                "source_quote": quote,
                "verification_status": "quote_found",
                "reason": vague_item["reason"]
            })

    # 7. Detect critical blockers from missing checklist fields.
    detected_blockers = detect_critical_blockers(
        checklist_missing
    )

    # The API schema expects critical_blockers to be strings.
    for blocker in detected_blockers:
        label = blocker["label"]

        if label not in result_data["critical_blockers"]:
            result_data["critical_blockers"].append(label)

    # 8. Generate deterministic questions for critical blockers.
    result_data["client_questions"] = generate_questions_for_blockers(
        result_data["missing_fields"],
        result_data["critical_blockers"],
        result_data["client_questions"],
    )

    return result_data
