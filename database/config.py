from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
    """
    Central database configuration.

    Defaults to SQLite for local development.
    Can be overridden using the DATABASE_URL
    environment variable.
    """

    database_url: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///crypto_brain.db",
    )

    echo: bool = os.getenv(
        "DATABASE_ECHO",
        "false",
    ).lower() == "true"
