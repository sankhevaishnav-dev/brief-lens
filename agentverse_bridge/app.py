"""Authenticated HTTP-to-ACP bridge for the BriefLens Agentverse reviewer."""
from __future__ import annotations

import asyncio
import hmac
import os
from contextlib import asynccontextmanager, suppress
from datetime import datetime
from uuid import uuid4

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from uagents import Agent, Context
from uagents_core.contrib.protocols.chat import (
    ChatMessage,
    TextContent,
    chat_protocol_spec,
)
from uagents import Protocol


AGENT_ADDRESS = os.environ.get("AGENTVERSE_REVIEWER_ADDRESS", "").strip()
BRIDGE_TOKEN = os.environ.get("AGENTVERSE_BRIDGE_TOKEN", "").strip()
AGENT_SEED = os.environ.get("UAGENTS_SEED", "").strip()
REQUEST_TIMEOUT = float(os.environ.get("AGENTVERSE_REQUEST_TIMEOUT", "50"))
MAX_QUEUE_SIZE = int(os.environ.get("AGENTVERSE_MAX_QUEUE_SIZE", "20"))

if not AGENT_ADDRESS or not BRIDGE_TOKEN or not AGENT_SEED:
    raise RuntimeError(
        "AGENTVERSE_REVIEWER_ADDRESS, AGENTVERSE_BRIDGE_TOKEN and UAGENTS_SEED are required."
    )

agent = Agent(
    name="brief-lens-conflict-bridge",
    seed=AGENT_SEED,
    port=int(os.environ.get("UAGENTS_PORT", "8001")),
    mailbox=True,
)
chat_protocol = Protocol(spec=chat_protocol_spec)
agent.include(chat_protocol)

class ReviewRequest(BaseModel):
    original_brief: str = Field(min_length=10, max_length=10000)
    client_reply: str = Field(min_length=2, max_length=10000)
    reviewer_question: str | None = Field(default=None, max_length=300)


class ReviewResponse(BaseModel):
    report: str


class ReviewJob:
    def __init__(self, prompt: str):
        self.prompt = prompt
        self.future: asyncio.Future[str] = asyncio.get_running_loop().create_future()


queue: asyncio.Queue[ReviewJob] = asyncio.Queue(maxsize=MAX_QUEUE_SIZE)


def make_chat_message(text: str) -> ChatMessage:
    return ChatMessage(
        timestamp=datetime.utcnow(),
        msg_id=uuid4(),
        content=[TextContent(type="text", text=text)],
    )


@agent.on_interval(period=0.2)
async def process_review_queue(ctx: Context):
    try:
        job = queue.get_nowait()
    except asyncio.QueueEmpty:
        return

    try:
        response, _status = await ctx.send_and_receive(
            AGENT_ADDRESS,
            make_chat_message(job.prompt),
            ChatMessage,
            timeout=int(REQUEST_TIMEOUT),
        )
        if response is None:
            raise RuntimeError("Reviewer did not return a chat response.")

        report = "\\n".join(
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
        queue.task_done()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    agent_task = asyncio.create_task(agent.run_async())
    try:
        yield
    finally:
        agent_task.cancel()
        with suppress(asyncio.CancelledError):
            await agent_task


app = FastAPI(title="BriefLens Agentverse Bridge", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok", "queue_capacity": MAX_QUEUE_SIZE}


@app.post("/v1/conflict-review", response_model=ReviewResponse)
async def conflict_review(
    request: ReviewRequest,
    authorization: str | None = Header(default=None),
):
    supplied = authorization.removeprefix("Bearer ").strip() if authorization else ""
    if not hmac.compare_digest(supplied, BRIDGE_TOKEN):
        raise HTTPException(status_code=401, detail="Unauthorized.")

    prompt = (
        "ORIGINAL BRIEF:\\n"
        f"{request.original_brief.strip()}\\n\\n"
        "CLIENT REPLY:\\n"
        f"{request.client_reply.strip()}"
    )
    if request.reviewer_question and request.reviewer_question.strip():
        prompt += f"\\n\\nREVIEWER QUESTION:\\n{request.reviewer_question.strip()}"

    try:
        job = ReviewJob(prompt)
        queue.put_nowait(job)
    except asyncio.QueueFull:
        raise HTTPException(status_code=503, detail="Reviewer queue is busy. Retry shortly.")

    try:
        report = await asyncio.wait_for(asyncio.shield(job.future), timeout=REQUEST_TIMEOUT + 5)
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Reviewer timed out.")
    except RuntimeError:
        raise HTTPException(status_code=502, detail="Reviewer request failed.")

    return ReviewResponse(report=report)
