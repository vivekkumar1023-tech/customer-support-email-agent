"""In-memory store for all processed emails + agent results.

Every email that goes through the pipeline is recorded here so the
Inbox UI can display the full history with agent output.
"""

from datetime import datetime
from src.core.logging import get_logger

logger = get_logger(__name__)

# Each entry: { email_id, sender, subject, body, agent_response, processed_at }
_PROCESSED_EMAILS: list[dict] = []


def save_processed_email(
    email_id: str,
    sender: str,
    subject: str,
    body: str,
    agent_response: dict,
) -> dict:
    """Persist a processed email with its agent output."""
    record = {
        "email_id": email_id,
        "sender": sender,
        "subject": subject,
        "body": body,
        "agent_response": agent_response,
        "processed_at": datetime.now().isoformat(),
    }
    _PROCESSED_EMAILS.append(record)
    logger.info("Saved processed email %s", email_id)
    return record


def get_all_processed_emails() -> list[dict]:
    """Return all processed emails, most recent first."""
    return list(reversed(_PROCESSED_EMAILS))


def get_processed_email(email_id: str) -> dict | None:
    """Return a single processed email by ID, or None."""
    for record in _PROCESSED_EMAILS:
        if record["email_id"] == email_id:
            return record
    return None


def get_email_count() -> int:
    """Return total number of processed emails."""
    return len(_PROCESSED_EMAILS)
