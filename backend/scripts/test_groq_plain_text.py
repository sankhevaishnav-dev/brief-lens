"""Check whether Groq works without JSON constraints.

Run from backend:
    python scripts/test_groq_plain_text.py

Never prints the API key.
"""
import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
if not key:
    print("ERROR: GROQ_API_KEY is not configured.")
    sys.exit(1)

headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
base = "https://api.groq.com/openai/v1"

print(f"Configured model: {model}")

try:
    models_response = requests.get(f"{base}/models", headers=headers, timeout=15)
    print(f"Models endpoint HTTP status: {models_response.status_code}")
    if models_response.ok:
        ids = [item.get("id") for item in models_response.json().get("data", [])]
        print(f"Configured model listed by API: {model in ids}")
        print(f"Matching model IDs: {[item for item in ids if model in item]}")
    else:
        print(f"Models endpoint error: {models_response.text[:800]}")
except requests.RequestException as exc:
    print(f"Models endpoint request failed: {type(exc).__name__}: {exc}")

payload = {
    "model": model,
    "messages": [
        {"role": "user", "content": "Reply with exactly: BriefLens Groq connection works."}
    ],
    "temperature": 0,
    "max_tokens": 50,
}
print("\n--- Plain text completion (no response_format) ---")
try:
    response = requests.post(
        f"{base}/chat/completions",
        headers=headers,
        json=payload,
        timeout=20,
    )
    print(f"HTTP status: {response.status_code}")
    try:
        body = response.json()
    except ValueError:
        print(f"Non-JSON response: {response.text[:800]}")
        sys.exit(0)
    if response.ok:
        print("Completion:", body.get("choices", [{}])[0].get("message", {}).get("content", "")[:500])
    else:
        error = body.get("error", {})
        print("Error type:", error.get("type", "not supplied"))
        print("Error code:", error.get("code", "not supplied"))
        print("Error message:", error.get("message", response.text[:800]))
except requests.RequestException as exc:
    print(f"Completion request failed: {type(exc).__name__}: {exc}")
