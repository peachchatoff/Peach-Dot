"""Agent entry point.

The model provider and orchestration are intentionally not wired yet.
Do not return fabricated assistant answers from this placeholder.
"""

from .schemas import ChatRequest, ChatResponse


def handle_chat(request: ChatRequest) -> ChatResponse:
    """Return an explicit not-configured response until the agent is implemented."""
    return ChatResponse(
        status="not_configured",
        detail=(
            "Peach Dot's agent is not connected to an AI model yet. "
            "The API foundation is running, but no conversation was processed."
        ),
    )
