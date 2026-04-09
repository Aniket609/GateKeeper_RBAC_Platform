"""
Application configuration and settings.

Loads configuration from environment variables with sensible defaults.
Supports JWT secret configuration via GATEKEEPER_SECRET_KEY environment variable.
"""

import os
import secrets
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Final


def _generate_secret() -> str:
    """Generate a secure secret key, preferring environment variable if set."""
    env_secret = os.environ.get("GATEKEEPER_SECRET_KEY")
    if env_secret:
        return env_secret
    return secrets.token_urlsafe(32)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env")
    SECRET_KEY: str = _generate_secret()
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30


settings: Final[Settings] = Settings()