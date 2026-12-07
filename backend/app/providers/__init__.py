"""Convenience functions for provider adapters."""

from .anthropic_provider import generate as call_anthropic
from .openai_provider import generate as call_openai

__all__ = ["call_anthropic", "call_openai"]
