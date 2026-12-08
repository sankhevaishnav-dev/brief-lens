"""Live end-to-end test of BriefLens' Gemini-to-Groq failover path.

Run from backend:
    python scripts/test_groq_failover_pipeline.py

Gemini calls are deliberately simulated as transient 503 failures. The Groq
request is real. Credentials are loaded from the backend .env and never printed.
"""
import os
import sys
import time
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from dotenv import load_dotenv
from google.genai import errors

load_dotenv(BACKEND_ROOT / ".env")

if not os.getenv("GROQ_API_KEY"):
    print("ERROR: GROQ_API_KEY is not configured in backend/.env or environment.")
    raise SystemExit(1)

# A dummy key is sufficient because the Gemini client is replaced below.
os.environ.setdefault("GEMINI_API_KEY", "simulated-gemini-failure")
os.environ.setdefault("GEMINI_MODEL", "gemini-primary-simulated")
os.environ.setdefault("GEMINI_FALLBACK_MODEL", "gemini-fallback-simulated")
os.environ.setdefault("GROQ_MODEL", "openai/gpt-oss-120b")

from app.services import ai_service
from app.validator.quote_verifier import verify_requirement_quotes


class SimulatedGeminiModels:
    """Force both Gemini attempts down the transient-failure branch."""

    def __init__(self):
        self.calls = []

    def generate_content(self, **kwargs):
        self.calls.append(kwargs.get("model"))
        raise errors.ServerError(
            503,
            {
                "error": {
                    "code": 503,
                    "message": "Simulated Gemini service unavailable",
                    "status": "UNAVAILABLE",
                }
            },
            None,
        )


class SimulatedGeminiClient:
    def __init__(self):
        self.models = SimulatedGeminiModels()


source = (
    "Build a bakery website with 5 pages: Home, Menu, About, Gallery, and Contact. "
    "Customers must be able to place orders online. Online payment is not yet decided. "
    "The bakery will provide all website text and photos. The budget is INR 50,000. "
    "The website should launch by 30 June 2027."
)

fake_gemini = SimulatedGeminiClient()
real_gemini_client = ai_service.genai.Client
ai_service.genai.Client = lambda **kwargs: fake_gemini

started = time.perf_counter()
try:
    print("Testing complete BriefLens failover pipeline")
    print("Gemini primary: simulated HTTP 503")
    print("Gemini fallback: simulated HTTP 503")
    print(f"Groq fallback model: {os.getenv('GROQ_MODEL')}")

    result = ai_service.analyze_with_ai(source)
    elapsed = time.perf_counter() - started

    verified = verify_requirement_quotes(source, result["requirements"])
    quote_count = len(verified)
    found = sum(item["verification_status"] == "quote_found" for item in verified)
    unsupported_confirmed = [
        item["text"]
        for item in verified
        if item["status"] == "Confirmed"
        and item["verification_status"] != "quote_found"
    ]

    print(f"Gemini attempts: {len(fake_gemini.models.calls)}")
    print(f"Gemini models attempted: {', '.join(fake_gemini.models.calls)}")
    print("Groq failover: PASS")
    print(f"Full analysis pipeline time: {elapsed:.2f}s")
    print(f"Returned project type: {result['project_type']}")
    print(f"Project detail fields: {len(result['project_details'])}")
    print(f"Exact source quotes found: {found}/{quote_count}")
    print(f"Unsupported confirmed requirements: {len(unsupported_confirmed)}")
    print(f"Final missing fields: {len(result['missing_fields'])}")
    print(f"Final critical blockers: {len(result['critical_blockers'])}")
    print(f"Final client questions: {len(result['client_questions'])}")

    if len(fake_gemini.models.calls) != 2:
        raise RuntimeError("Expected exactly two simulated Gemini attempts.")
    if result["project_type"] != "website":
        raise RuntimeError("Expected website project routing.")
    if unsupported_confirmed:
        raise RuntimeError(
            "Unsupported confirmed requirements: " + "; ".join(unsupported_confirmed)
        )
    if found != quote_count:
        raise RuntimeError("One or more returned source quotes could not be verified.")

    print("RESULT: PASS — real Groq fallback completed the full BriefLens pipeline.")
except Exception as exc:
    print(f"RESULT: FAIL — {type(exc).__name__}: {exc}")
    raise SystemExit(1)
finally:
    ai_service.genai.Client = real_gemini_client
