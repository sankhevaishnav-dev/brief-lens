
import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

from app.schemas.brief import BriefAnalysisResponse

load_dotenv()


def load_website_checklist() -> dict:
    checklist_path = (
        Path(__file__).resolve().parent.parent
        / "checklists"
        / "website.json"
    )

    with checklist_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def verify_requirement_quotes(result: dict, original_text: str) -> dict:
    """Verify that every source quote exists in the original request."""

    for requirement in result.get("requirements", []):
        quote = requirement.get("source_quote", "")

        quote_exists = (
            isinstance(quote, str)
            and bool(quote.strip())
            and quote in original_text
        )

        if quote_exists:
            requirement["verification_status"] = "quote_found"
        else:
            requirement["verification_status"] = "quote_not_found"

            if requirement.get("status") == "Confirmed":
                requirement["status"] = "Unclear"

            requirement["reason"] = (
                (requirement.get("reason", "") + " ")
                + "The source quote could not be verified "
                "as an exact substring of the original request."
            ).strip()

    return result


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
- Do not add fields such as project_overview at the top level.
- Every requirement must have all five specified fields.
- A requirement can be "Confirmed" only when the request clearly specifies it.
- A Confirmed requirement must use an exact quote copied from the request.
- Subjective or vague descriptions such as "modern", "beautiful",
  "user-friendly", or "professional" must be marked "Unclear".
- Vague deadlines such as "next month", "soon", or "as early as possible"
  must be marked "Unclear".
- If a requirement needs clarification, use status "Unclear"
  and explain what needs clarification in the "reason" field.
- Never invent missing information. Use "TBC".
- Use only the allowed priority values: high, medium, low.
- Return valid JSON only.
- The brief must use only explicitly confirmed information.
- Never invent the target audience, business objectives,
  project scope or other details.
- Do not present Unclear requirements as confirmed facts in the brief.
- If the target audience is not explicitly stated, use "TBC".
- If a brief field contains unresolved information, mark it "TBC".
- An Unclear requirement may be mentioned with an explicit
  clarification note, but never as a settled decision.
- Do not infer customer preferences, business goals or
  technical features from the type of business.
- Every deliverable must be an object containing exactly two fields:
  "item" (string) and "desc" (string).
- Never return deliverables as plain strings.
- Extract project details into the project_details object.
- Use only information explicitly stated in the client request.
- If a detail is not provided, return an empty string.
- Do not guess or infer missing values.
- Preserve negative requirements, such as "no online payments".
- Keep every project_details value as a string.

CLIENT REQUEST:
{original_text}
"""

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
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

    result = BriefAnalysisResponse.model_validate_json(response.text)
    result_data = result.model_dump()

    result_data = verify_requirement_quotes(
        result_data,
        original_text
    )

    # Run deterministic website checklist detection
    checklist = load_website_checklist()

    checklist_missing = detect_missing_fields(
        result_data["project_details"],
        checklist
    )

    # Merge checklist gaps with AI-generated missing fields
    
    # Build a mapping between checklist keys and labels
    checklist_lookup = {}

    for field in checklist.get("fields", []):
        key = field["field"].casefold()
        label = field.get("label", field["field"])
        checklist_lookup[key] = {
            "label": label,
            "critical": field.get("critical", False)
        }
        checklist_lookup[label.casefold()] = {
            "label": label,
            "critical": field.get("critical", False)
        }

    # Normalize AI-generated fields
    existing_fields = set()

    for item in result_data["missing_fields"]:
        field_name = str(item.get("field", "")).strip().casefold()

        if field_name in checklist_lookup:
            details = checklist_lookup[field_name]
            item["field"] = details["label"]
            item["priority"] = (
                "high" if details["critical"] else "medium"
            )
            existing_fields.add(details["label"].casefold())
        else:
            existing_fields.add(field_name)

    # Merge deterministic checklist gaps
    for item in checklist_missing:
        label = item["label"]

        if label.casefold() not in existing_fields:
            result_data["missing_fields"].append({
                "field": label,
                "value": "TBC",
                "priority": "high" if item["critical"] else "medium"
            })
            existing_fields.add(label.casefold())

        if item["critical"] and label not in result_data["critical_blockers"]:
            result_data["critical_blockers"].append(label)


    return result_data


def detect_missing_fields(extracted_data: dict, checklist: dict) -> list:
    """Find checklist fields that are missing from extracted data."""

    missing_fields = []

    for field in checklist.get("fields", []):
        field_name = field.get("field")
        label = field.get("label", field_name)

        value = extracted_data.get(field_name)

        is_missing = (
            value is None
            or (
                isinstance(value, str)
                and (
                    not value.strip()
                    or value.strip().upper() == "TBC"
                )
            )
            or (isinstance(value, (list, dict)) and len(value) == 0)
        )

        if is_missing:
            missing_fields.append({
                "field": field_name,
                "label": label,
                "critical": field.get("critical", False),
                "status": "TBC"
            })

    return missing_fields
