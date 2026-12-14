"""HTTP adapter for a separately hosted Agentverse communication bridge.

The bridge owns uAgents mailbox connectivity and request/reply correlation.
This keeps the FastAPI worker independent of the uAgents event loop.
"""
import logging
import os
from time import perf_counter

import httpx


logger = logging.getLogger(__name__)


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
        logger.warning(
            "agentverse_review_unavailable reason=missing_configuration"
        )
        raise AgentverseUnavailable("Agentverse reviewer is not configured.")

    payload = {
        "original_brief": original_brief,
        "client_reply": client_reply,
        "reviewer_question": reviewer_question,
    }
    timeout = httpx.Timeout(45.0, connect=5.0)
    started = perf_counter()
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{bridge_url}/v1/conflict-review",
                json=payload,
                headers={"Authorization": f"Bearer {bridge_token}"},
            )
            elapsed_ms = round((perf_counter() - started) * 1000)
            response.raise_for_status()
            try:
                data = response.json()
            except ValueError as error:
                logger.warning(
                    "agentverse_review_failed category=invalid_json "
                    "upstream_status=%s elapsed_ms=%s",
                    response.status_code,
                    elapsed_ms,
                )
                raise AgentverseUnavailable(
                    "Agentverse reviewer returned an invalid response."
                ) from error
    except httpx.HTTPStatusError as error:
        elapsed_ms = round((perf_counter() - started) * 1000)
        logger.warning(
            "agentverse_review_failed category=upstream_http_error "
            "upstream_status=%s elapsed_ms=%s",
            error.response.status_code,
            elapsed_ms,
        )
        raise AgentverseUnavailable(
            "Agentverse reviewer could not complete the request."
        ) from error
    except httpx.TimeoutException as error:
        elapsed_ms = round((perf_counter() - started) * 1000)
        logger.warning(
            "agentverse_review_failed category=timeout elapsed_ms=%s",
            elapsed_ms,
        )
        raise AgentverseUnavailable(
            "Agentverse reviewer timed out."
        ) from error
    except httpx.RequestError as error:
        elapsed_ms = round((perf_counter() - started) * 1000)
        logger.warning(
            "agentverse_review_failed category=connection_error "
            "error_type=%s elapsed_ms=%s",
            type(error).__name__,
            elapsed_ms,
        )
        raise AgentverseUnavailable(
            "Agentverse reviewer could not be reached."
        ) from error

    report = data.get("report") if isinstance(data, dict) else None
    if not isinstance(report, str) or not report.strip():
        logger.warning(
            "agentverse_review_failed category=invalid_payload elapsed_ms=%s",
            round((perf_counter() - started) * 1000),
        )
        raise AgentverseUnavailable("Agentverse reviewer returned an invalid response.")

    logger.info(
        "agentverse_review_completed elapsed_ms=%s",
        round((perf_counter() - started) * 1000),
    )
    return report.strip()
