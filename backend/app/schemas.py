"""Typed API contracts for Peach Dot."""

from typing import Literal

from pydantic import BaseModel, Field

Workspace = Literal["personal", "peach_corp"]


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    service: str = "peach-dot-api"
    version: str = "0.1.0"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8_000)
    workspace: Workspace
    conversation_id: str | None = Field(default=None, max_length=128)


class ChatResponse(BaseModel):
    status: Literal["not_configured"]
    detail: str
