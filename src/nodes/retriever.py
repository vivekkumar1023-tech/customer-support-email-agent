"""Node: retrieve relevant knowledge-base context via FAISS.

1. Uses the LLM to generate an optimised search query from the email.
2. Queries the FAISS vector store for the top-k matching documents.
3. Returns concatenated context (with source + relevance score) for the
   generation step.
"""

from src.graph.state import EmailState
from src.services.llm_service import get_llm
from src.services.vector_store import load_vector_store
from src.prompts.templates import RETRIEVAL_QUERY_TEMPLATE
from src.core.logging import get_logger

logger = get_logger(__name__)

_TOP_K = 4  # number of documents to retrieve
_SCORE_THRESHOLD = 1.5  # max L2 distance (lower = more similar for FAISS)


def retrieve_node(state: EmailState) -> dict:
    """Search the knowledge base and return relevant context."""

    subject = state.get("subject", "")
    body = state.get("body", "")

    logger.info("Retrieving context for email %s", state.get("email_id", "unknown"))

    # Step 1 – build a search query via the LLM
    try:
        llm = get_llm()
        query_prompt = RETRIEVAL_QUERY_TEMPLATE.format(subject=subject, body=body)
        query_response = llm.invoke(query_prompt)
        retrieval_query = (
            query_response.content.strip()
            if hasattr(query_response, "content")
            else str(query_response).strip()
        )
    except Exception as exc:
        logger.warning("Query generation failed, falling back to subject: %s", exc)
        retrieval_query = f"{subject} {body[:200]}"

    # Step 2 – search FAISS with scores
    store = load_vector_store()
    if store is None:
        logger.warning("No FAISS index found – skipping retrieval")
        return {
            "retrieval_query": retrieval_query,
            "retrieved_context": "",
        }

    try:
        results = store.similarity_search_with_score(retrieval_query, k=_TOP_K)

        # Format each chunk with its source and relevance score
        context_parts: list[str] = []
        for doc, score in results:
            source = doc.metadata.get("filename", "unknown")
            # Lower L2 distance = more relevant
            context_parts.append(
                f"[Source: {source} | Relevance: {score:.3f}]\n{doc.page_content}"
            )
            logger.debug("  → %s  (score %.3f)", source, score)

        context = "\n\n---\n\n".join(context_parts)
        logger.info(
            "Retrieved %d documents (scores: %s)",
            len(results),
            ", ".join(f"{s:.3f}" for _, s in results),
        )
    except Exception as exc:
        logger.error("FAISS search failed: %s", exc)
        context = ""

    return {
        "retrieval_query": retrieval_query,
        "retrieved_context": context,
    }
