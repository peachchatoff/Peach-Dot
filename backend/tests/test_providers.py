import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.providers import anthropic_provider, openai_provider


class OpenAIProviderTests(unittest.TestCase):
    @patch("app.providers.openai_provider.OpenAI")
    def test_returns_generated_text(self, mock_openai):
        mock_openai.return_value.responses.create.return_value = (
            SimpleNamespace(output_text="  Bonjour Peach Dot !  ")
        )

        result = openai_provider.generate(
            api_key="fake-key",
            model="fake-model",
            message="Bonjour",
            max_output_tokens=100,
        )

        self.assertEqual(result, "Bonjour Peach Dot !")

    @patch("app.providers.openai_provider.OpenAI")
    def test_rejects_empty_response(self, mock_openai):
        mock_openai.return_value.responses.create.return_value = (
            SimpleNamespace(output_text="   ")
        )

        with self.assertRaises(RuntimeError):
            openai_provider.generate(
                api_key="fake-key",
                model="fake-model",
                message="Bonjour",
                max_output_tokens=100,
            )


class AnthropicProviderTests(unittest.TestCase):
    @patch("app.providers.anthropic_provider.Anthropic")
    def test_returns_generated_text(self, mock_anthropic):
        mock_anthropic.return_value.messages.create.return_value = (
            SimpleNamespace(
                content=[
                    SimpleNamespace(type="text", text="Bonjour Peach Dot !")
                ]
            )
        )

        result = anthropic_provider.generate(
            api_key="fake-key",
            model="fake-model",
            message="Bonjour",
            max_output_tokens=100,
        )

        self.assertEqual(result, "Bonjour Peach Dot !")

    @patch("app.providers.anthropic_provider.Anthropic")
    def test_rejects_empty_response(self, mock_anthropic):
        mock_anthropic.return_value.messages.create.return_value = (
            SimpleNamespace(content=[])
        )

        with self.assertRaises(RuntimeError):
            anthropic_provider.generate(
                api_key="fake-key",
                model="fake-model",
                message="Bonjour",
                max_output_tokens=100,
            )


if __name__ == "__main__":
    unittest.main()
