"""Pydantic models representing customer emails."""

from datetime import datetime
from pydantic import BaseModel, Field


class EmailInput(BaseModel):
    """Incoming customer email payload from the API."""

    sender: str = Field(..., description="Customer email address")
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Full email body text")


class EmailMetadata(BaseModel):
    """Metadata attached to a processed email."""

    email_id: str = Field(..., description="Unique identifier for the email")
    category: str | None = Field(None, description="Classified category")
    sentiment: str | None = Field(None, description="Detected sentiment")
    priority: str | None = Field(None, description="Assigned priority level")
    requires_human_review: bool = Field(False, description="Flagged for human review")


class EmailRecord(BaseModel):
    """Full record persisted after processing (used by email service)."""

    email_id: str
    sender: str
    subject: str
    body: str
    category: str | None = None
    sentiment: str | None = None
    priority: str | None = None
    draft_reply: str | None = None
    final_reply: str | None = None
    requires_human_review: bool = False
    human_approved: bool = False
    follow_up_needed: bool = False
    follow_up_date: str | None = None
    status: str = "pending"  # pending | awaiting_review | completed | follow_up_scheduled
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
