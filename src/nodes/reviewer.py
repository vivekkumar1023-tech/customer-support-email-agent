"""Nodes: review gate (auto-triage) + human review.

review_gate_node  – decides whether the draft can be auto-sent or must go
                    through human review (complex / urgent / complaint cases).
human_review_node – simulates a human review step. In production this would
                    pause the graph and wait for a real human decision via the
                    API.  For now it auto-approves the draft and logs a note.
"""

from src.graph.state import EmailState
from src.services.llm_service import get_llm
from src.prompts.templates import REVIEW_REPLY_TEMPLATE
from src.utils.helpers import safe_parse_json
from src.core.logging import get_logger

logger = get_logger(__name__)

# Categories / priorities that always require human eyes
_HUMAN_REVIEW_CATEGORIES = {"complaint"}
_HUMAN_REVIEW_PRIORITIES = {"urgent", "high"}


# ── Review gate ──────────────────────────────────────────────
def review_gate_node(state: EmailState) -> dict:
    """Decide whether the email needs human review.

    Rules (any match → human review):
      • priority is urgent or high
      • category is complaint
      • LLM quality-check says "not approved"
      • sentiment is negative with high priority
    """

    category = state.get("category", "")
    priority = state.get("priority", "")
    sentiment = state.get("sentiment", "")

    # ── Rule-based fast path ─────────────────────────────────
    reasons: list[str] = []
    if category in _HUMAN_REVIEW_CATEGORIES:
        reasons.append(f"Category is '{category}'")
    if priority in _HUMAN_REVIEW_PRIORITIES:
        reasons.append(f"Priority is '{priority}'")
    if sentiment == "negative" and priority in {"medium", "high", "urgent"}:
        reasons.append("Negative sentiment with elevated priority")

    if reasons:
        reason_text = "; ".join(reasons)
        logger.info("Human review required: %s", reason_text)
        return {
            "requires_human_review": True,
            "human_review_reason": reason_text,
            "status": "awaiting_review",
        }

    # ── LLM quality check (for non-obvious cases) ───────────
    try:
        llm = get_llm()
        prompt = REVIEW_REPLY_TEMPLATE.format(
            subject=state.get("subject", ""),
            body=state.get("body", ""),
            draft_reply=state.get("draft_reply", ""),
        )
        response = llm.invoke(prompt)
        raw = response.content if hasattr(response, "content") else str(response)
        parsed = safe_parse_json(raw)

        if not parsed.get("approved", True):
            feedback = parsed.get("feedback", "LLM flagged quality issue")
            logger.info("LLM review flagged for human review: %s", feedback)
            return {
                "requires_human_review": True,
                "human_review_reason": f"LLM quality check: {feedback}",
                "status": "awaiting_review",
            }
    except Exception as exc:
        logger.warning("LLM review failed – auto-approving: %s", exc)

    # ── Auto-approved ────────────────────────────────────────
    logger.info("Draft auto-approved for email %s", state.get("email_id", "unknown"))
    return {
        "requires_human_review": False,
        "human_review_reason": "",
        "final_reply": state.get("draft_reply", ""),
        "human_approved": True,
        "status": "completed",
    }


# ── Human review ─────────────────────────────────────────────
def human_review_node(state: EmailState) -> dict:
    """Simulate a human review step.

    In a real deployment this node would:
      1. Push the draft to a review queue (DB / message broker).
      2. Pause execution (LangGraph interrupt / checkpoint).
      3. Resume once the human submits a decision via the API.

    For now, we auto-approve and log the event so the rest of the
    pipeline can be tested end-to-end.
    """

    email_id = state.get("email_id", "unknown")
    logger.info(
        "📋 Email %s placed in human review queue. Reason: %s",
        email_id,
        state.get("human_review_reason", "N/A"),
    )

    # Auto-approve with the existing draft (swap with real logic later)
    return {
        "human_approved": True,
        "final_reply": state.get("draft_reply", ""),
        "status": "completed",
    }
