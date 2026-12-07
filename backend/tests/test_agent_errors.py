"""Tests for safe handling of provider outages without real API calls."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException
from pydantic import SecretStr

from app.agent import handle_chat
from app.schemas import ChatRequest


def make_settings(*, openai=True, anthropic=True):
    available = set()
    if openai:
        available.add("openai")
    if anthropic:
        available.add("anthropic")

    return SimpleNamespace(
        openai_api_key=SecretStr("fake-openai-key") if openai else None,
        anthropic_api_key=SecretStr("fake-anthropic-key") if anthropic else None,
        openai_model="fake-openai-model",
        anthropic_model="fake-anthropic-model",
        max_output_tokens=100,
        configured_providers=lambda: available,
    )


class AgentProviderErrorTests(unittest.TestCase):
    @patch("app.agent.call_openai", side_effect=TimeoutError("private network detail"))
    @patch("app.agent.get_settings")
    def test_openai_timeout_returns_sanitized_502(self, mock_settings, mock_call):
        mock_settings.return_value = make_settings()
        request = ChatRequest(message="Bonjour", workspace="personal", task="general")

        with self.assertRaises(HTTPException) as caught:
            handle_chat(request)

        self.assertEqual(caught.exception.status_code, 502)
        self.assertEqual(
            caught.exception.detail,
            "The selected AI provider could not complete the request.",
        )
        self.assertNotIn("private network detail", str(caught.exception.detail))
        mock_call.assert_called_once()

    @patch("app.agent.call_anthropic", side_effect=ConnectionError("private provider detail"))
    @patch("app.agent.get_settings")
    def test_anthropic_connection_error_returns_sanitized_502(
        self, mock_settings, mock_call
    ):
        mock_settings.return_value = make_settings()
        request = ChatRequest(
            message="Explique-moi ceci", workspace="personal", task="reasoning"
        )

        with self.assertRaises(HTTPException) as caught:
            handle_chat(request)

        self.assertEqual(caught.exception.status_code, 502)
        self.assertEqual(
            caught.exception.detail,
            "The selected AI provider could not complete the request.",
        )
        self.assertNotIn("private provider detail", str(caught.exception.detail))
        mock_call.assert_called_once()

    @patch("app.agent.get_settings")
    def test_no_available_provider_returns_503(self, mock_settings):
        mock_settings.return_value = make_settings(openai=False, anthropic=False)
        request = ChatRequest(message="Bonjour", workspace="personal", task="general")

        with self.assertRaises(HTTPException) as caught:
            handle_chat(request)

        self.assertEqual(caught.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main()
