"""Peach Dot agent entry point with provider-independent routing."""

from fastapi import HTTPException

from .ai.router import AIRouter, NoProviderAvailableError
from .config import get_settings
from .providers import call_anthropic, call_openai
from .schemas import ChatRequest, ChatResponse

_router = AIRouter()


def handle_chat(request: ChatRequest) -> ChatResponse:
    settings = get_settings()
    available = settings.configured_providers()

    try:
        decision = _router.choose(request.task, available)
    except NoProviderAvailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    try:
        if decision.provider == "openai":
            reply = call_openai(
                api_key=settings.openai_api_key.get_secret_value(),
                model=settings.openai_model,
                message=request.message,
                max_output_tokens=settings.max_output_tokens,
            )
            model = settings.openai_model
        else:
            reply = call_anthropic(
                api_key=settings.anthropic_api_key.get_secret_value(),
                model=settings.anthropic_model,
                message=request.message,
                max_output_tokens=settings.max_output_tokens,
            )
            model = settings.anthropic_model
    except Exception as exc:
        # Do not expose provider responses, credentials, or internal details to clients.
        raise HTTPException(
            status_code=502,
            detail="The selected AI provider could not complete the request.",
        ) from exc

    return ChatResponse(
        status="ok",
        reply=reply,
        provider=decision.provider,
        model=model,
        workspace=request.workspace,
    )
