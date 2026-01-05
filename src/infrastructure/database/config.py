"""
Database configuration.

Handles database connection settings from environment variables.
"""

import os
from typing import Optional

from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    """Database configuration settings."""
    
    database_url: str = os.getenv(
        "DATABASE_URL",
        "sqlite+aiosqlite:///./inventory.db"  # Default to SQLite for easy development
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
db_settings = DatabaseSettings()

