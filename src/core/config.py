"""Application-wide settings loaded from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration sourced from .env."""

    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.1"

    # FAISS / Embeddings
    FAISS_INDEX_PATH: str = "src/data/faiss_index"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"

    # FastAPI
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    APP_ENV: str = "development"
    LOG_LEVEL: str = "info"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Singleton settings instance used across the app
settings = Settings()
