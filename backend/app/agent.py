"""Peach Dot agent entry point with provider-independent routing."""

from fastapi import HTTPException

from .ai.router import AIRouter, NoProviderAvailableError
from .config import get_settings
from .providers import call_anthropic, call_openai
from .schemas import ChatRequest, ChatResponse

_router = AIRouter()


def _call_provider(provider, settings, request):
    """Call one configured provider and return its reply and model name."""
    if provider == "openai":
        reply = call_openai(
            api_key=settings.openai_api_key.get_secret_value(),
            model=settings.openai_model,
            message=request.message,
            max_output_tokens=settings.max_output_tokens,
        )
        return reply, settings.openai_model

    reply = call_anthropic(
        api_key=settings.anthropic_api_key.get_secret_value(),
        model=settings.anthropic_model,
        message=request.message,
        max_output_tokens=settings.max_output_tokens,
    )
    return reply, settings.anthropic_model


def handle_chat(request: ChatRequest) -> ChatResponse:
    settings = get_settings()
    available = settings.configured_providers()

    try:
        decision = _router.choose(request.task, available)
    except NoProviderAvailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    # Try the preferred provider first, then the other configured provider.
    candidates = [decision.provider]
    fallback = "anthropic" if decision.provider == "openai" else "openai"
    if fallback in available:
        candidates.append(fallback)

    last_error = None
    for provider in candidates:
        try:
            reply, model = _call_provider(provider, settings, request)
            return ChatResponse(
                status="ok",
                reply=reply,
                provider=provider,
                model=model,
                workspace=request.workspace,
            )
        except Exception as exc:
            # Keep provider details private and try the next configured provider.
            last_error = exc

    # Do not expose provider responses, credentials, or internal details to clients.
    raise HTTPException(
        status_code=502,
        detail="The configured AI providers could not complete the request.",
    ) from last_error
