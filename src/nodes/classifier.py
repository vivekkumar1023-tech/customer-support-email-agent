"""Node: classify the incoming email (category, sentiment, priority).

Calls the LLM with the classification prompt and parses the structured
JSON response into state fields.
"""

from src.graph.state import EmailState
from src.services.llm_service import get_llm
from src.prompts.templates import CLASSIFY_EMAIL_TEMPLATE
from src.utils.helpers import safe_parse_json
from src.core.logging import get_logger

logger = get_logger(__name__)

# Allowed values – used for fallback validation
_CATEGORIES = {"billing", "technical_support", "account", "general_inquiry", "complaint", "feedback"}
_SENTIMENTS = {"positive", "neutral", "negative"}
_PRIORITIES = {"low", "medium", "high", "urgent"}


def classify_node(state: EmailState) -> dict:
    """Classify the email's intent, sentiment and priority via the LLM."""

    subject = state.get("subject", "")
    body = state.get("body", "")

    logger.info("Classifying email %s", state.get("email_id", "unknown"))

    try:
        llm = get_llm()
        prompt = CLASSIFY_EMAIL_TEMPLATE.format(subject=subject, body=body)
        response = llm.invoke(prompt)

        # LLM returns an AIMessage – extract the text content
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed = safe_parse_json(raw_text)

        category = parsed.get("category", "general_inquiry")
        sentiment = parsed.get("sentiment", "neutral")
        priority = parsed.get("priority", "medium")

        # Validate against allowed values
        if category not in _CATEGORIES:
            category = "general_inquiry"
        if sentiment not in _SENTIMENTS:
            sentiment = "neutral"
        if priority not in _PRIORITIES:
            priority = "medium"

        logger.info(
            "Classification result – category=%s  sentiment=%s  priority=%s",
            category, sentiment, priority,
        )

        return {
            "category": category,
            "sentiment": sentiment,
            "priority": priority,
        }

    except Exception as exc:
        logger.error("Classification failed: %s", exc)
        return {
            "category": "general_inquiry",
            "sentiment": "neutral",
            "priority": "medium",
            "error": f"Classification error: {exc}",
        }
