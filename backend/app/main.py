"""Peach Dot API — local development foundation."""

from fastapi import FastAPI

from .agent import handle_chat
from .schemas import ChatRequest, ChatResponse, HealthResponse

app = FastAPI(
    title="Peach Dot API",
    description="Backend foundation for the Peach Corp personal AI agent.",
    version="0.2.0",
)


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    return HealthResponse(version="0.2.0")


@app.post("/api/v1/chat", response_model=ChatResponse, tags=["agent"])
def chat(request: ChatRequest) -> ChatResponse:
    """Route a chat request to the selected configured AI provider."""
    return handle_chat(request)
