"""HTTP adapter for a separately hosted Agentverse communication bridge.

The bridge owns uAgents mailbox connectivity and request/reply correlation.
This keeps the FastAPI worker independent of the uAgents event loop.
"""
import os
import httpx


class AgentverseUnavailable(RuntimeError):
    pass


async def review_conflict(
    original_brief: str,
    client_reply: str,
    reviewer_question: str | None = None,
) -> str:
    bridge_url = os.getenv("AGENTVERSE_BRIDGE_URL", "").strip().rstrip("/")
    bridge_token = os.getenv("AGENTVERSE_BRIDGE_TOKEN", "").strip()
    if not bridge_url or not bridge_token:
        raise AgentverseUnavailable("Agentverse reviewer is not configured.")

    payload = {
        "original_brief": original_brief,
        "client_reply": client_reply,
        "reviewer_question": reviewer_question,
    }
    timeout = httpx.Timeout(45.0, connect=5.0)
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{bridge_url}/v1/conflict-review",
                json=payload,
                headers={"Authorization": f"Bearer {bridge_token}"},
            )
            response.raise_for_status()
            data = response.json()
    except (httpx.HTTPError, ValueError) as error:
        raise AgentverseUnavailable("Agentverse reviewer could not complete the request.") from error

    report = data.get("report") if isinstance(data, dict) else None
    if not isinstance(report, str) or not report.strip():
        raise AgentverseUnavailable("Agentverse reviewer returned an invalid response.")
    return report.strip()
