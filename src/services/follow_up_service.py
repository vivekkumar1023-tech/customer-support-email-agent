"""Follow-up scheduling service.

Maintains an in-memory list of scheduled follow-ups.
In production, swap with a database-backed task queue (Celery, APScheduler, etc.).
"""

from src.core.logging import get_logger

logger = get_logger(__name__)

_FOLLOW_UPS: list[dict] = []


def schedule_follow_up(
    email_id: str,
    sender: str,
    subject: str,
    follow_up_date: str,
    reason: str,
) -> None:
    """Record a follow-up entry."""
    entry = {
        "email_id": email_id,
        "sender": sender,
        "subject": subject,
        "follow_up_date": follow_up_date,
        "reason": reason,
        "completed": False,
    }
    _FOLLOW_UPS.append(entry)
    logger.info("Follow-up scheduled: %s → %s", email_id, follow_up_date)


def get_pending_follow_ups() -> list[dict]:
    """Return all follow-ups not yet completed."""
    return [f for f in _FOLLOW_UPS if not f["completed"]]


def complete_follow_up(email_id: str) -> bool:
    """Mark a follow-up as completed. Returns True if found."""
    for entry in _FOLLOW_UPS:
        if entry["email_id"] == email_id and not entry["completed"]:
            entry["completed"] = True
            logger.info("Follow-up completed: %s", email_id)
            return True
    return False
