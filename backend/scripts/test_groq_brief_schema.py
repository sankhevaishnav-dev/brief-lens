"""Live Groq check using BriefLens' actual website response schema.

Run from backend: python scripts/test_groq_brief_schema.py
Uses GROQ_API_KEY and optional GROQ_MODEL; never prints credentials.
"""
import json
import os
import sys
import time

from dotenv import load_dotenv
from pydantic import ValidationError

from app.schemas.brief import BriefAnalysisResponse
from app.services.ai_service import (
    _generate_with_groq,
    build_groq_fallback_prompt,
    load_project_checklist,
)
from app.validator.quote_verifier import verify_requirement_quotes

load_dotenv()
if not os.getenv("GROQ_API_KEY"):
    print("ERROR: GROQ_API_KEY is not configured.")
    sys.exit(1)

model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
project_type = "website"
checklist = load_project_checklist(project_type)
detail_fields = {
    field["field"]: ""
    for field in checklist.get("fields", [])
}

source = (
    "Build a bakery website with 5 pages: Home, Menu, About, Gallery, and Contact. "
    "Customers must be able to place orders online. Online payment is not yet decided. "
    "The bakery will provide all website text and photos. The budget is INR 50,000. "
    "The website should launch by 30 June 2027."
)
prompt = build_groq_fallback_prompt(source, detail_fields)

print(f"Testing Groq model: {model}")
print(
    f"Schema: actual BriefLens website schema "
    f"({len(detail_fields)} project detail fields)"
)
started = time.perf_counter()
try:
    generated = _generate_with_groq(prompt)
    elapsed = time.perf_counter() - started
    print(f"Generation completed in {elapsed:.2f}s")
    parsed = json.loads(generated.text)
    validated = BriefAnalysisResponse.model_validate(parsed)
    print("Pydantic validation: PASS")

    requirements = [item.model_dump() for item in validated.requirements]
    verified = verify_requirement_quotes(source, requirements)
    found = sum(item["verification_status"] == "quote_found" for item in verified)
    unsupported = [
        item["text"] for item in verified
        if item["status"] == "Confirmed" and item["verification_status"] != "quote_found"
    ]
    print(f"Exact source quotes found: {found}/{len(verified)}")
    print(f"Unsupported confirmed requirements: {len(unsupported)}")
    if unsupported:
        for item in unsupported:
            print(f"  - {item}")
        print("RESULT: REVIEW REQUIRED")
        sys.exit(2)
    print("RESULT: PASS — full schema and evidence checks passed")
except (ValueError, ValidationError, KeyError, TypeError) as exc:
    print(f"RESULT: FAIL — {type(exc).__name__}: {exc}")
    sys.exit(1)
