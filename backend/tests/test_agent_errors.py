"""Tests for provider fallback and safe outage handling without real API calls."""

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
    @patch("app.agent.call_anthropic", side_effect=ConnectionError("private Claude detail"))
    @patch("app.agent.call_openai", side_effect=TimeoutError("private OpenAI detail"))
    @patch("app.agent.get_settings")
    def test_both_providers_failing_returns_sanitized_502(
        self, mock_settings, mock_openai, mock_anthropic
    ):
        mock_settings.return_value = make_settings()
        request = ChatRequest(message="Bonjour", workspace="personal", task="general")

        with self.assertRaises(HTTPException) as caught:
            handle_chat(request)

        self.assertEqual(caught.exception.status_code, 502)
        self.assertEqual(
            caught.exception.detail,
            "The configured AI providers could not complete the request.",
        )
        self.assertNotIn("private", str(caught.exception.detail))
        mock_openai.assert_called_once()
        mock_anthropic.assert_called_once()

    @patch("app.agent.call_anthropic", side_effect=ConnectionError("private Claude detail"))
    @patch("app.agent.call_openai", side_effect=TimeoutError("private OpenAI detail"))
    @patch("app.agent.get_settings")
    def test_both_providers_failing_for_reasoning_returns_sanitized_502(
        self, mock_settings, mock_openai, mock_anthropic
    ):
        mock_settings.return_value = make_settings()
        request = ChatRequest(
            message="Explique-moi ceci", workspace="personal", task="reasoning"
        )

        with self.assertRaises(HTTPException) as caught:
            handle_chat(request)

        self.assertEqual(caught.exception.status_code, 502)
        self.assertNotIn("private", str(caught.exception.detail))
        mock_anthropic.assert_called_once()
        mock_openai.assert_called_once()

    @patch("app.agent.call_anthropic", return_value="Réponse de Claude")
    @patch("app.agent.call_openai", side_effect=TimeoutError("OpenAI unavailable"))
    @patch("app.agent.get_settings")
    def test_falls_back_to_anthropic_when_openai_fails(
        self, mock_settings, mock_openai, mock_anthropic
    ):
        mock_settings.return_value = make_settings()
        request = ChatRequest(message="Bonjour", workspace="personal", task="general")

        response = handle_chat(request)

        self.assertEqual(response.reply, "Réponse de Claude")
        self.assertEqual(response.provider, "anthropic")
        self.assertEqual(response.model, "fake-anthropic-model")
        mock_openai.assert_called_once()
        mock_anthropic.assert_called_once()

    @patch("app.agent.call_openai", return_value="Réponse OpenAI")
    @patch("app.agent.call_anthropic", side_effect=ConnectionError("Claude unavailable"))
    @patch("app.agent.get_settings")
    def test_falls_back_to_openai_when_anthropic_fails(
        self, mock_settings, mock_anthropic, mock_openai
    ):
        mock_settings.return_value = make_settings()
        request = ChatRequest(
            message="Analyse ceci", workspace="personal", task="reasoning"
        )

        response = handle_chat(request)

        self.assertEqual(response.reply, "Réponse OpenAI")
        self.assertEqual(response.provider, "openai")
        self.assertEqual(response.model, "fake-openai-model")
        mock_anthropic.assert_called_once()
        mock_openai.assert_called_once()

    @patch("app.agent.call_openai", side_effect=TimeoutError("private detail"))
    @patch("app.agent.get_settings")
    def test_single_configured_provider_failure_returns_sanitized_502(
        self, mock_settings, mock_openai
    ):
        mock_settings.return_value = make_settings(openai=True, anthropic=False)
        request = ChatRequest(message="Bonjour", workspace="personal", task="general")

        with self.assertRaises(HTTPException) as caught:
            handle_chat(request)

        self.assertEqual(caught.exception.status_code, 502)
        self.assertNotIn("private detail", str(caught.exception.detail))
        mock_openai.assert_called_once()

    @patch("app.agent.get_settings")
    def test_no_available_provider_returns_503(self, mock_settings):
        mock_settings.return_value = make_settings(openai=False, anthropic=False)
        request = ChatRequest(message="Bonjour", workspace="personal", task="general")

        with self.assertRaises(HTTPException) as caught:
            handle_chat(request)

        self.assertEqual(caught.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main()
