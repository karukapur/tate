from __future__ import annotations
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    # Env var name for OpenRouter API key
    openrouter_env: str = "OPENROUTER_API_KEY"
    # Base URL for OpenRouter
    base_url: str = "https://openrouter.ai/api/v1"
    # Model to use
    model: str = "deepseek/deepseek-chat-v3.1:free"

    @property
    def api_key(self) -> str | None:
        key = os.environ.get(self.openrouter_env, "").strip()
        return key or None

SETTINGS = Settings()