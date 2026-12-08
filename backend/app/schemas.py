"""Typed API contracts for Peach Dot."""

from typing import Literal

from pydantic import BaseModel, Field

Workspace = Literal["personal", "peach_corp"]
TaskType = Literal["general", "reasoning", "coding", "creative"]


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    service: str = "peach-dot-api"
    version: str = "0.1.0"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8_000)
    workspace: Workspace
    task: TaskType = "general"
    conversation_id: str | None = Field(default=None, max_length=128)


class ChatResponse(BaseModel):
    status: Literal["ok"]
    reply: str
    provider: Literal["openai", "anthropic"]
    model: str
    workspace: Workspace
    conversation_id: str


class ConversationCreateRequest(BaseModel):
    workspace: Workspace
    title: str = Field(default="Nouvelle conversation", min_length=1, max_length=120)


class ConversationRenameRequest(BaseModel):
    workspace: Workspace
    title: str = Field(min_length=1, max_length=120)


class ConversationDeleteRequest(BaseModel):
    workspace: Workspace


class MemoryCreateRequest(BaseModel):
    workspace: Workspace
    content: str = Field(min_length=1, max_length=4_000)
    category: str | None = Field(default=None, max_length=80)
