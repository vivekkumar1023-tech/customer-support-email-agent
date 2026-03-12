"""Human review queue service.

In-memory queue where emails flagged for human review are held.
A real deployment would use a database table or message broker.
"""

from src.core.logging import get_logger

logger = get_logger(__name__)

_REVIEW_QUEUE: list[dict] = []


def enqueue_for_review(
    email_id: str,
    sender: str,
    subject: str,
    body: str,
    category: str | None,
    priority: str | None,
    draft_reply: str,
    reason: str,
) -> None:
    """Add an email to the human review queue."""
    entry = {
        "email_id": email_id,
        "sender": sender,
        "subject": subject,
        "body": body,
        "category": category,
        "priority": priority,
        "draft_reply": draft_reply,
        "reason": reason,
        "status": "pending",
        "reviewer_notes": None,
    }
    _REVIEW_QUEUE.append(entry)
    logger.info("Email %s enqueued for human review: %s", email_id, reason)


def get_review_queue() -> list[dict]:
    """Return all items currently pending review."""
    return [item for item in _REVIEW_QUEUE if item["status"] == "pending"]


def resolve_review(email_id: str, approved: bool, notes: str | None = None) -> dict | None:
    """Mark a review item as resolved. Returns the item or None."""
    for item in _REVIEW_QUEUE:
        if item["email_id"] == email_id and item["status"] == "pending":
            item["status"] = "approved" if approved else "rejected"
            item["reviewer_notes"] = notes
            logger.info("Review resolved for %s: %s", email_id, item["status"])
            return item
    return None
