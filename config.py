"""
config.py

Centralized application configuration.

All environment variable access happens here and nowhere else in the
codebase. This keeps secrets out of business logic, makes configuration
testable, and gives a single place to validate required values.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Load variables from a local .env file (if present) into the process
# environment. In production, real environment variables should be used
# instead of a .env file.
load_dotenv()

logger = logging.getLogger(__name__)


class ConfigurationError(Exception):
    """Raised when required configuration is missing or invalid."""


def _get_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError:
        logger.warning("Invalid float for %s=%r, using default %s", name, value, default)
        return default


def _get_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        logger.warning("Invalid int for %s=%r, using default %s", name, value, default)
        return default


@dataclass(frozen=True)
class Config:
    """Immutable application configuration snapshot."""

    openai_api_key: str
    openai_model: str
    openai_temperature: float
    flask_secret_key: str
    flask_debug: bool
    flask_host: str
    flask_port: int
    max_code_length: int
    request_timeout_seconds: int
    log_level: str

    @staticmethod
    def load() -> "Config":
        """Loads and validates configuration from environment variables.

        Raises:
            ConfigurationError: if a required value (e.g. OPENAI_API_KEY) is missing.
        """
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise ConfigurationError(
                "OPENAI_API_KEY is not set. Copy '.env.example' to '.env' and set "
                "OPENAI_API_KEY to a valid OpenAI API key before starting the app."
            )

        return Config(
            openai_api_key=api_key,
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
            openai_temperature=_get_float("OPENAI_TEMPERATURE", 0.3),
            flask_secret_key=os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me"),
            flask_debug=_get_bool("FLASK_DEBUG", False),
            flask_host=os.getenv("FLASK_HOST", "127.0.0.1"),
            flask_port=_get_int("FLASK_PORT", 5000),
            max_code_length=_get_int("MAX_CODE_LENGTH", 20000),
            request_timeout_seconds=_get_int("REQUEST_TIMEOUT_SECONDS", 60),
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        )


def configure_logging(log_level: str) -> None:
    """Configures root logging for the whole application (used instead of print())."""
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )
