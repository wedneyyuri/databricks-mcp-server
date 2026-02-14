"""
Configuration settings for the Databricks MCP server.
"""

import logging
import os
import sys
from typing import Any, Dict, Optional

# Import dotenv if available, but don't require it
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("WARNING: python-dotenv not found, environment variables must be set manually", file=sys.stderr)

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings

logger = logging.getLogger(__name__)

# Version
VERSION = "0.1.0"


class Settings(BaseSettings):
    """Base settings for the application."""

    # Databricks API configuration
    DATABRICKS_HOST: str
    DATABRICKS_TOKEN: SecretStr

    # Server configuration
    SERVER_HOST: str = "127.0.0.1"
    SERVER_PORT: int = 8000
    DEBUG: bool = False

    # Logging
    LOG_LEVEL: str = "INFO"

    # Version
    VERSION: str = VERSION

    @field_validator("DATABRICKS_HOST")
    def validate_databricks_host(cls, v: str) -> str:
        """Validate Databricks host URL. Only HTTPS is allowed."""
        if not v.startswith("https://"):
            raise ValueError("DATABRICKS_HOST must start with https://")
        return v.rstrip("/")

    @field_validator("DATABRICKS_TOKEN")
    def validate_databricks_token(cls, v: SecretStr) -> SecretStr:
        """Validate that the token is not a placeholder."""
        token_value = v.get_secret_value()
        if not token_value or token_value in ("dapi_token_placeholder", "your_databricks_token_here"):
            raise ValueError(
                "DATABRICKS_TOKEN must be set to a valid token. "
                "Check your .env file or environment variables."
            )
        return v

    class Config:
        """Pydantic configuration."""

        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()


def get_api_headers() -> Dict[str, str]:
    """Get headers for Databricks API requests."""
    return {
        "Authorization": f"Bearer {settings.DATABRICKS_TOKEN.get_secret_value()}",
        "Content-Type": "application/json",
    }


def get_databricks_api_url(endpoint: str) -> str:
    """
    Construct the full Databricks API URL.

    Args:
        endpoint: The API endpoint path, e.g., "/api/2.0/clusters/list"

    Returns:
        Full URL to the Databricks API endpoint
    """
    if not endpoint.startswith("/"):
        endpoint = f"/{endpoint}"

    return f"{settings.DATABRICKS_HOST}{endpoint}" 