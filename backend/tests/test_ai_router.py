import unittest

from app.ai.router import AIRouter, NoProviderAvailableError


class AIRouterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.router = AIRouter()

    def test_general_tasks_prefer_openai(self) -> None:
        decision = self.router.choose("general", {"openai", "anthropic"})
        self.assertEqual(decision.provider, "openai")
        self.assertFalse(decision.used_fallback)

    def test_reasoning_tasks_prefer_anthropic(self) -> None:
        decision = self.router.choose("reasoning", {"openai", "anthropic"})
        self.assertEqual(decision.provider, "anthropic")
        self.assertFalse(decision.used_fallback)

    def test_falls_back_to_openai_if_anthropic_is_unavailable(self) -> None:
        decision = self.router.choose("reasoning", {"openai"})
        self.assertEqual(decision.provider, "openai")
        self.assertTrue(decision.used_fallback)

    def test_fails_if_no_provider_is_available(self) -> None:
        with self.assertRaises(NoProviderAvailableError):
            self.router.choose("general", set())


if __name__ == "__main__":
    unittest.main()
