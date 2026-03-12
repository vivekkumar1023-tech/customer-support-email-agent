"""Pydantic models for API and agent responses."""

from pydantic import BaseModel, Field


class AgentResponse(BaseModel):
    """Response returned after the agent processes an email."""

    email_id: str = Field(..., description="Email identifier")
    reply_body: str = Field(..., description="Generated reply text")
    category: str | None = Field(None, description="Email category")
    sentiment: str | None = Field(None, description="Detected sentiment")
    priority: str | None = Field(None, description="Assigned priority level")
    requires_human_review: bool = Field(False, description="Needs human approval")
    follow_up_scheduled: bool = Field(False, description="Follow-up was scheduled")
    status: str = Field("completed", description="Processing status")


class HumanReviewRequest(BaseModel):
    """Payload sent for human review queue."""

    email_id: str
    sender: str
    subject: str
    body: str
    category: str | None = None
    priority: str | None = None
    draft_reply: str
    reason: str = Field(..., description="Why human review is needed")


class HumanReviewDecision(BaseModel):
    """Human reviewer's decision on a flagged email."""

    email_id: str = Field(..., description="Email being reviewed")
    approved: bool = Field(..., description="True = approve draft, False = provide revision")
    revised_reply: str | None = Field(None, description="Optional revised reply text")
    notes: str | None = Field(None, description="Reviewer notes")


class FollowUpRecord(BaseModel):
    """A scheduled follow-up entry."""

    email_id: str
    sender: str
    subject: str
    follow_up_date: str
    reason: str


class HealthCheck(BaseModel):
    """Simple health-check response."""

    status: str = "ok"
    version: str = "0.1.0"
