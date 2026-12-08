"""Isolate Groq JSON output from the full BriefLens analysis prompt.

Run from backend:
    python scripts/test_groq_json_mode.py

Uses GROQ_API_KEY and optional GROQ_MODEL from the environment.
Never prints the API key.
"""
import json
import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
URL = "https://api.groq.com/openai/v1/chat/completions"

if not API_KEY:
    print("ERROR: GROQ_API_KEY is not configured.")
    sys.exit(1)

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

messages = [
    {
        "role": "system",
        "content": "Return only a valid JSON object. Do not include markdown.",
    },
    {
        "role": "user",
        "content": 'Extract the project name from this sentence: "Build a bakery website." '
                   'Return JSON with exactly one key, project_name, whose value is a string.',
    },
]

formats = [
    (
        "JSON Object Mode",
        {"type": "json_object"},
    ),
    (
        "Strict minimal JSON Schema",
        {
            "type": "json_schema",
            "json_schema": {
                "name": "minimal_test",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {"project_name": {"type": "string"}},
                    "required": ["project_name"],
                    "additionalProperties": False,
                },
            },
        },
    ),
]

print(f"Testing Groq model: {MODEL}")
for label, response_format in formats:
    payload = {
        "model": MODEL,
        "messages": messages,
        "response_format": response_format,
        "temperature": 0,
        "max_tokens": 100,
    }
    print(f"\n--- {label} ---")
    try:
        response = requests.post(
            URL,
            headers=headers,
            json=payload,
            timeout=20,
        )
        print(f"HTTP status: {response.status_code}")
        try:
            body = response.json()
        except ValueError:
            print(f"Non-JSON response: {response.text[:1000]}")
            continue

        if response.ok:
            content = body.get("choices", [{}])[0].get("message", {}).get("content", "")
            print(f"Response: {content[:1000]}")
            try:
                parsed = json.loads(content)
                print(f"Local JSON parse: PASS ({type(parsed).__name__})")
            except (TypeError, json.JSONDecodeError) as exc:
                print(f"Local JSON parse: FAIL ({exc})")
        else:
            error = body.get("error", {})
            print(f"Error code: {error.get('code', 'not supplied')}")
            print(f"Error message: {error.get('message', response.text[:1000])}")
            failed_generation = error.get("failed_generation")
            if failed_generation:
                print(f"Failed generation: {str(failed_generation)[:1000]}")
    except requests.RequestException as exc:
        print(f"Request failed: {type(exc).__name__}: {exc}")
