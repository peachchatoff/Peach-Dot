"""Provider-independent routing decisions for Peach Dot.

This module chooses a provider; it does not make API calls.
"""

from dataclasses import dataclass
from typing import Literal

ProviderName = Literal["openai", "anthropic"]
TaskType = Literal["general", "reasoning", "coding", "creative"]


@dataclass(frozen=True)
class RouteDecision:
    provider: ProviderName
    reason: str
    used_fallback: bool = False


class NoProviderAvailableError(RuntimeError):
    """Raised when no configured provider can handle a request."""


class AIRouter:
    """Selects a configured provider using explicit, easy-to-change rules."""

    _preferred_provider: dict[TaskType, ProviderName] = {
        "general": "openai",
        "reasoning": "anthropic",
        "coding": "openai",
        "creative": "openai",
    }

    def choose(self, task: TaskType, available: set[ProviderName]) -> RouteDecision:
        if not available:
            raise NoProviderAvailableError(
                "No AI provider is configured. Add a provider key to backend/.env."
            )

        preferred = self._preferred_provider[task]
        if preferred in available:
            return RouteDecision(
                provider=preferred,
                reason=f"Preferred provider for the '{task}' task.",
            )

        # OpenAI is the initial general fallback when it is configured.
        if "openai" in available:
            return RouteDecision(
                provider="openai",
                reason=f"Preferred provider '{preferred}' is unavailable; using OpenAI.",
                used_fallback=True,
            )

        # If only Anthropic is configured, it can receive any supported task.
        if "anthropic" in available:
            return RouteDecision(
                provider="anthropic",
                reason=f"Only configured provider for the '{task}' task.",
                used_fallback=True,
            )

        raise NoProviderAvailableError("No supported AI provider is available.")
