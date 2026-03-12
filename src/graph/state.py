"""Graph state schema shared across all nodes."""

from __future__ import annotations
from typing import TypedDict


class EmailState(TypedDict, total=False):
    """State that flows through the LangGraph workflow.

    Every node reads from / writes to this shared state dict.
    """

    # ── Input ────────────────────────────────────
    email_id: str
    sender: str
    subject: str
    body: str

    # ── Classification ───────────────────────────
    category: str
    sentiment: str
    priority: str

    # ── Retrieval ────────────────────────────────
    retrieval_query: str
    retrieved_context: str

    # ── Generation ───────────────────────────────
    draft_reply: str

    # ── Human review gate ────────────────────────
    requires_human_review: bool
    human_review_reason: str
    human_approved: bool
    human_revised_reply: str | None

    # ── Final output ─────────────────────────────
    final_reply: str
    reply_sent: bool

    # ── Follow-up ────────────────────────────────
    follow_up_needed: bool
    follow_up_date: str | None
    follow_up_reason: str | None

    # ── Status / errors ──────────────────────────
    status: str  # pending | awaiting_review | completed | follow_up_scheduled
    error: str | None
