"""Application settings loaded from backend/.env."""

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    app_env: str = "development"
    openai_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    peach_dot_worker_url: str | None = None
    peach_dot_api_token: SecretStr | None = None
    openai_model: str = "gpt-6.2-astra"
    anthropic_model: str = "claude-sonnet-5-5"
    max_output_tokens: int = 512

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def configured_providers(self) -> set[str]:
        """Return provider names only; never return or log secret values."""
        providers: set[str] = set()
        if self.openai_api_key and self.openai_api_key.get_secret_value().strip():
            providers.add("openai")
        if self.anthropic_api_key and self.anthropic_api_key.get_secret_value().strip():
            providers.add("anthropic")
        return providers


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
