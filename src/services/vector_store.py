"""FAISS vector-store service – loading, saving, and querying.

Uses HuggingFace sentence-transformers for embeddings so the knowledge
base works independently of Ollama (faster, runs locally on CPU).
"""

from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)

# Module-level cache so the model is loaded only once
_embeddings_instance: HuggingFaceEmbeddings | None = None


def get_embeddings() -> HuggingFaceEmbeddings:
    """Return a cached HuggingFace sentence-transformer embeddings instance."""
    global _embeddings_instance
    if _embeddings_instance is None:
        logger.info(
            "Loading embedding model: %s (first call – may download weights)",
            settings.EMBEDDING_MODEL,
        )
        _embeddings_instance = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _embeddings_instance


def load_vector_store() -> FAISS | None:
    """Load a persisted FAISS index from disk, or return None."""
    index_path = Path(settings.FAISS_INDEX_PATH)
    if not index_path.exists():
        return None
    try:
        store = FAISS.load_local(
            str(index_path),
            get_embeddings(),
            allow_dangerous_deserialization=True,
        )
        logger.info("FAISS index loaded from %s", index_path)
        return store
    except Exception as exc:
        logger.error("Failed to load FAISS index: %s", exc)
        return None


def save_vector_store(store: FAISS) -> None:
    """Persist a FAISS index to disk."""
    index_path = Path(settings.FAISS_INDEX_PATH)
    index_path.mkdir(parents=True, exist_ok=True)
    store.save_local(str(index_path))
    logger.info("FAISS index saved to %s", index_path)
