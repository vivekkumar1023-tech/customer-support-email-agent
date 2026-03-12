"""LLM service – thin wrapper around the Ollama-backed LangChain LLM."""

from langchain_ollama import ChatOllama
from src.core.config import settings


def get_llm() -> ChatOllama:
    """Return a ChatOllama instance configured from app settings."""
    return ChatOllama(
        base_url=settings.OLLAMA_BASE_URL,
        model=settings.OLLAMA_MODEL,
        temperature=0.3,
    )
