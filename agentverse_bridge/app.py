"""Authenticated HTTP-to-ACP bridge for the BriefLens Agentverse reviewer."""
from __future__ import annotations

import asyncio
import hmac
from datetime import datetime, timezone
import os
from contextlib import asynccontextmanager, suppress
from dataclasses import dataclass

from fastapi import FastAPI, Header, HTTPException, Request, Response
import httpx
from pydantic import BaseModel, Field, field_validator
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement, ChatMessage, TextContent, chat_protocol_spec,
)


@dataclass
class ReviewJob:
    prompt: str
    future: asyncio.Future[str]


class ReviewRequest(BaseModel):
    original_brief: str = Field(min_length=10, max_length=10000)
    client_reply: str = Field(min_length=2, max_length=10000)
    reviewer_question: str | None = Field(default=None, max_length=300)

    @field_validator("original_brief", "client_reply", "reviewer_question", mode="before")
    @classmethod
    def normalize_text(cls, value):
        if not isinstance(value, str):
            return value
        normalized = value.strip()
        return normalized or None


class ReviewResponse(BaseModel):
    report: str


def _is_authorized(authorization: str | None, expected_token: str) -> bool:
    if not authorization or not authorization.startswith("Bearer "):
        return False
    supplied = authorization.removeprefix("Bearer ").strip()
    return bool(supplied) and hmac.compare_digest(supplied, expected_token)


def _build_prompt(request: ReviewRequest) -> str:
    prompt = (
        "ORIGINAL BRIEF:\n"
        f"{request.original_brief}\n\n"
        "CLIENT REPLY:\n"
        f"{request.client_reply}"
    )
    if request.reviewer_question:
        prompt += f"\n\nREVIEWER QUESTION:\n{request.reviewer_question}"
    return prompt


def _required_setting(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Required bridge setting is missing: {name}")
    return value


def _build_agent(loop: asyncio.AbstractEventLoop, review_queue: asyncio.Queue[ReviewJob]):
    """Build the mailbox agent on the exact loop used by the ASGI server."""
    agent = Agent(
        name="brief-lens-conflict-bridge",
        seed=_required_setting("UAGENTS_SEED"),
        port=int(os.environ.get("UAGENTS_PORT", "8001")),
        proxy=True,
        loop=loop,
    )
    chat_protocol = Protocol(spec=chat_protocol_spec)

    @chat_protocol.on_message(ChatMessage)
    async def acknowledge_chat_message(ctx: Context, sender: str, msg: ChatMessage):
        await ctx.send(
            sender,
            ChatAcknowledgement(
                timestamp=datetime.now(timezone.utc),
                acknowledged_msg_id=msg.msg_id,
            ),
        )

    @chat_protocol.on_message(ChatAcknowledgement)
    async def receive_chat_acknowledgement(ctx: Context, sender: str, msg: ChatAcknowledgement):
        ctx.logger.debug("Received chat acknowledgement.")

    agent.include(chat_protocol, publish_manifest=True)

    target_address = _required_setting("AGENTVERSE_REVIEWER_ADDRESS")
    request_timeout = float(os.environ.get("AGENTVERSE_REQUEST_TIMEOUT", "50"))

    @agent.on_interval(period=0.2)
    async def process_review_queue(ctx: Context):
        try:
            job = review_queue.get_nowait()
        except asyncio.QueueEmpty:
            return

        try:
            if job.future.cancelled():
                return

            response, status = await ctx.send_and_receive(
                target_address,
                ChatMessage(content=[TextContent(type="text", text=job.prompt)]),
                response_type=ChatMessage,
                timeout=int(request_timeout),
            )
            if not isinstance(response, ChatMessage):
                raise RuntimeError(f"Unexpected Agentverse response status: {status}")

            report = "\n".join(
                item.text for item in response.content if isinstance(item, TextContent)
            ).strip()
            if not report:
                raise RuntimeError("Reviewer returned an empty response.")
            if not job.future.done():
                job.future.set_result(report)
        except Exception:
            if not job.future.done():
                job.future.set_exception(RuntimeError("Agentverse reviewer request failed."))
            ctx.logger.warning("Conflict review request failed; details suppressed.")
        finally:
            review_queue.task_done()

    return agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    loop = asyncio.get_running_loop()
    queue_capacity = int(os.environ.get("AGENTVERSE_MAX_QUEUE_SIZE", "20"))
    review_queue: asyncio.Queue[ReviewJob] = asyncio.Queue(maxsize=queue_capacity)
    agent = _build_agent(loop, review_queue)
    agent_task = asyncio.create_task(agent.run_async())
    app.state.review_queue = review_queue
    app.state.agent_task = agent_task
    try:
        yield
    finally:
        agent_task.cancel()
        with suppress(asyncio.CancelledError):
            await agent_task
        while not review_queue.empty():
            job = review_queue.get_nowait()
            if not job.future.done():
                job.future.cancel()
            review_queue.task_done()


app = FastAPI(title="BriefLens Agentverse Bridge", lifespan=lifespan)


@app.api_route("/submit", methods=["POST", "HEAD"])
async def agentverse_submit(request: Request):
    """Expose the internal uAgent /submit endpoint on Render's public port."""
    upstream_url = f"http://127.0.0.1:{int(os.environ.get('UAGENTS_PORT', '8001'))}/submit"
    forwarded_headers = {
        key: value
        for key, value in request.headers.items()
        if key.lower() in {"content-type", "x-uagents-address", "x-uagents-connection", "user-agent"}
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            upstream = await client.request(
                request.method,
                upstream_url,
                content=await request.body() if request.method == "POST" else None,
                headers=forwarded_headers,
            )
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Agent endpoint unavailable.")
    response_headers = {
        key: value
        for key, value in upstream.headers.items()
        if key.lower() in {"content-type", "x-uagents-status", "x-uagents-response-time-hint"}
    }
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        headers=response_headers,
    )


@app.get("/health")
async def health(request: Request):
    queue = getattr(request.app.state, "review_queue", None)
    return {
        "status": "ok" if queue is not None else "starting",
        "queue_capacity": queue.maxsize if queue is not None else None,
    }


@app.post("/v1/conflict-review", response_model=ReviewResponse)
async def conflict_review(
    request: ReviewRequest,
    http_request: Request,
    authorization: str | None = Header(default=None),
):
    bridge_token = _required_setting("AGENTVERSE_BRIDGE_TOKEN")
    if not _is_authorized(authorization, bridge_token):
        raise HTTPException(status_code=401, detail="Unauthorized.")

    review_queue: asyncio.Queue[ReviewJob] = http_request.app.state.review_queue
    job = ReviewJob(
        _build_prompt(request),
        asyncio.get_running_loop().create_future(),
    )
    try:
        review_queue.put_nowait(job)
    except asyncio.QueueFull:
        raise HTTPException(status_code=503, detail="Reviewer queue is busy. Retry shortly.")

    timeout = float(os.environ.get("AGENTVERSE_REQUEST_TIMEOUT", "50")) + 5
    try:
        report = await asyncio.wait_for(job.future, timeout=timeout)
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Reviewer timed out.")
    except RuntimeError:
        raise HTTPException(status_code=502, detail="Reviewer request failed.")

    return ReviewResponse(report=report)
