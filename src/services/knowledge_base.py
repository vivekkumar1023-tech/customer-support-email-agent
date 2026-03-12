"""Knowledge-base ingestion service.

Loads text/markdown documents from src/data/knowledge_base/, splits them
into chunks, and builds (or updates) the FAISS vector index using
HuggingFace sentence-transformer embeddings.
"""

from pathlib import Path

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

from src.services.vector_store import get_embeddings, save_vector_store, load_vector_store
from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)

_KB_DIR = Path("src/data/knowledge_base")
_CHUNK_SIZE = 600
_CHUNK_OVERLAP = 120


def _index_exists() -> bool:
    """Return True if a FAISS index is already persisted on disk."""
    idx = Path(settings.FAISS_INDEX_PATH)
    return idx.exists() and (idx / "index.faiss").exists()


def ingest_knowledge_base(force: bool = False) -> int:
    """Read all .txt / .md files from the KB directory, embed, and persist.

    Args:
        force: If True, rebuild even when an index already exists.

    Returns the number of document chunks indexed.
    """
    if not force and _index_exists():
        logger.info("FAISS index already exists – skipping rebuild (use force=True to rebuild)")
        return 0

    if not _KB_DIR.exists():
        logger.warning("Knowledge-base directory not found: %s", _KB_DIR)
        return 0

    # Load .txt files
    loader = DirectoryLoader(
        str(_KB_DIR),
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        show_progress=False,
    )
    documents = loader.load()

    # Also load .md files if any
    md_loader = DirectoryLoader(
        str(_KB_DIR),
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        show_progress=False,
    )
    documents.extend(md_loader.load())

    if not documents:
        logger.warning("No documents found in %s", _KB_DIR)
        return 0

    # Add source metadata
    for doc in documents:
        source = Path(doc.metadata.get("source", ""))
        doc.metadata["filename"] = source.name
        doc.metadata["category"] = source.stem  # e.g. "billing", "account"

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=_CHUNK_SIZE,
        chunk_overlap=_CHUNK_OVERLAP,
        separators=["\n\n", "\nQ:", "\n-", "\n", " ", ""],
    )
    chunks = splitter.split_documents(documents)

    logger.info(
        "Loaded %d documents → %d chunks (chunk_size=%d, overlap=%d)",
        len(documents), len(chunks), _CHUNK_SIZE, _CHUNK_OVERLAP,
    )

    embeddings = get_embeddings()
    store = FAISS.from_documents(chunks, embeddings)
    save_vector_store(store)

    logger.info(
        "✅ FAISS index built (%d vectors) and saved to %s",
        len(chunks),
        settings.FAISS_INDEX_PATH,
    )
    return len(chunks)
