"""Node: send the final reply and schedule follow-ups if needed.

This is the last node in the graph. It:
  1. Sends the approved reply to the customer via the email service.
  2. Determines if a follow-up is warranted and records it.
"""

from datetime import datetime, timedelta

from src.graph.state import EmailState
from src.services.email_service import send_reply
from src.services.follow_up_service import schedule_follow_up
from src.core.logging import get_logger

logger = get_logger(__name__)

# Categories that typically benefit from a follow-up check-in
_FOLLOW_UP_CATEGORIES = {"technical_support", "billing", "complaint"}
_FOLLOW_UP_DAYS = 3  # default days until follow-up


def send_reply_node(state: EmailState) -> dict:
    """Send the final reply and optionally schedule a follow-up."""

    email_id = state.get("email_id", "unknown")
    sender = state.get("sender", "")
    subject = state.get("subject", "")
    final_reply = state.get("final_reply", "")

    # ── Send the reply ───────────────────────────────────────
    sent = False
    try:
        sent = send_reply(
            to=sender,
            subject=f"Re: {subject}",
            body=final_reply,
        )
        if sent:
            logger.info("✉️  Reply sent to %s for email %s", sender, email_id)
        else:
            logger.warning("Email service returned False for email %s", email_id)
    except Exception as exc:
        logger.error("Failed to send reply for email %s: %s", email_id, exc)

    # ── Determine if a follow-up is needed ───────────────────
    category = state.get("category", "")
    priority = state.get("priority", "")
    follow_up_needed = (
        category in _FOLLOW_UP_CATEGORIES or priority in {"high", "urgent"}
    )

    follow_up_date = None
    follow_up_reason = None

    if follow_up_needed:
        follow_up_date = (
            datetime.now() + timedelta(days=_FOLLOW_UP_DAYS)
        ).strftime("%Y-%m-%d")
        follow_up_reason = (
            f"Auto follow-up: category='{category}', priority='{priority}'"
        )
        schedule_follow_up(
            email_id=email_id,
            sender=sender,
            subject=subject,
            follow_up_date=follow_up_date,
            reason=follow_up_reason,
        )
        logger.info(
            "📅 Follow-up scheduled for %s on %s", email_id, follow_up_date
        )

    return {
        "reply_sent": sent,
        "follow_up_needed": follow_up_needed,
        "follow_up_date": follow_up_date,
        "follow_up_reason": follow_up_reason,
        "status": "follow_up_scheduled" if follow_up_needed else "completed",
    }
