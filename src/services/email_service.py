"""Email service – helpers for receiving and sending emails.

In production, plug in IMAP / SMTP or a third-party email API.
For now the service logs actions and maintains an in-memory outbox so the
rest of the pipeline can be tested end-to-end.
"""

from src.core.logging import get_logger

logger = get_logger(__name__)

# In-memory stores (replace with a real DB / message queue later)
_INBOX: list[dict] = []
_OUTBOX: list[dict] = []


def fetch_incoming_emails() -> list[dict]:
    """Fetch unread customer emails.

    Returns a list of dicts with keys: sender, subject, body.
    """
    # TODO: implement real email fetching (IMAP, Gmail API, etc.)
    logger.info("Fetching incoming emails (stub) – %d in inbox", len(_INBOX))
    return list(_INBOX)


def add_to_inbox(sender: str, subject: str, body: str) -> None:
    """Utility to simulate an incoming email (for testing / API)."""
    _INBOX.append({"sender": sender, "subject": subject, "body": body})


def send_reply(to: str, subject: str, body: str) -> bool:
    """Send an email reply to the customer.

    Returns True on success.
    """
    # TODO: implement real sending logic (SMTP, SendGrid, etc.)
    _OUTBOX.append({"to": to, "subject": subject, "body": body})
    logger.info("Reply queued → to=%s  subject=%s (%d chars)", to, subject, len(body))
    return True


def get_outbox() -> list[dict]:
    """Return all sent replies (useful for testing / admin)."""
    return list(_OUTBOX)
