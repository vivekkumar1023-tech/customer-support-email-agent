"""FastAPI dependency injection helpers."""

from functools import lru_cache
from src.core.config import Settings


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance for dependency injection."""
    return Settings()
