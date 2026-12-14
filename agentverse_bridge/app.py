"""Authenticated HTTP-to-ACP bridge for the BriefLens Agentverse reviewer."""
from __future__ import annotations

import asyncio
import hmac
import os
from contextlib import asynccontextmanager, suppress
from dataclasses import dataclass

from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field, field_validator
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatMessage,
    TextContent,
    chat_protocol_spec,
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
    supplied = authorization.removeprefix("Bearer ").strip() if authorization else ""
    return hmac.compare_digest(supplied, expected_token)


def _build_prompt(request: ReviewRequest) -> str:
    prompt = _build_prompt(request)

    job = ReviewJob(prompt, asyncio.get_running_loop().create_future())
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
