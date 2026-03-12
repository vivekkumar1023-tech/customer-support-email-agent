"""Node: generate a draft reply using the LLM + retrieved context.

Combines the customer email, classification metadata, and retrieved
knowledge-base context to produce an empathetic, professional response.
"""

from src.graph.state import EmailState

from src.services.llm_service import get_llm
from src.prompts.templates import GENERATE_REPLY_TEMPLATE
from src.core.logging import get_logger

logger = get_logger(__name__)


def generate_node(state: EmailState) -> dict:
    """Draft a reply using the LLM with RAG context."""

    subject = state.get("subject", "")
    body = state.get("body", "")
    context = state.get("retrieved_context", "")

    logger.info("Generating draft reply for email %s", state.get("email_id", "unknown"))

    # When no knowledge-base context was found, tell the LLM explicitly
    if not context.strip():
        context = "(No relevant knowledge-base articles were found.)"

    try:
        llm = get_llm()
        prompt = GENERATE_REPLY_TEMPLATE.format(
            context=context,
            subject=subject,
            body=body,
        )
        response = llm.invoke(prompt)
        draft = (
            response.content.strip()
            if hasattr(response, "content")
            else str(response).strip()
        )
        logger.info("Draft reply generated (%d chars)", len(draft))

        return {"draft_reply": draft}

    except Exception as exc:
        logger.error("Generation failed: %s", exc)
        fallback = (
            "Thank you for contacting us. We have received your email and "
            "a support representative will follow up with you shortly."
        )
        return {
            "draft_reply": fallback,
            "error": f"Generation error: {exc}",
        }
