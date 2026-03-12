"""API route definitions.

Endpoints:
  GET  /health               – liveness probe
  POST /process-email        – full agent pipeline
  GET  /emails               – all processed emails (for Inbox UI)
  GET  /emails/{email_id}    – single processed email detail
  GET  /review-queue         – items waiting for human review
  POST /review-decision      – submit a human review decision
  GET  /follow-ups           – pending follow-ups
  POST /follow-ups/complete  – mark a follow-up as done
  POST /ingest-knowledge     – rebuild the FAISS knowledge base
"""

import uuid
from fastapi import APIRouter, HTTPException

from src.schemas.email import EmailInput
from src.schemas.response import (
    AgentResponse,
    HealthCheck,
    HumanReviewDecision,
    FollowUpRecord,
)
from src.graph.workflow import build_graph
from src.services.human_review_service import get_review_queue, resolve_review
from src.services.follow_up_service import get_pending_follow_ups, complete_follow_up
from src.services.knowledge_base import ingest_knowledge_base
from src.services.email_store import (
    save_processed_email,
    get_all_processed_emails,
    get_processed_email,
    get_email_count,
)
from src.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()


# ── System ───────────────────────────────────────────────────
@router.get("/health", response_model=HealthCheck, tags=["system"])
async def health_check():
    """Liveness / readiness probe."""
    return HealthCheck()


# ── Main pipeline ────────────────────────────────────────────
@router.post("/process-email", response_model=AgentResponse, tags=["agent"])
async def process_email(email: EmailInput):
    """Accept a customer email and run it through the full agent graph.

    Flow: classify → retrieve → generate → review_gate → [human_review] → send_reply
    """
    email_id = str(uuid.uuid4())

    logger.info("Processing email %s from %s", email_id, email.sender)

    graph = build_graph()
    result = graph.invoke(
        {
            "email_id": email_id,
            "sender": email.sender,
            "subject": email.subject,
            "body": email.body,
        }
    )

    response = AgentResponse(
        email_id=email_id,
        reply_body=result.get("final_reply", ""),
        category=result.get("category"),
        sentiment=result.get("sentiment"),
        priority=result.get("priority"),
        requires_human_review=result.get("requires_human_review", False),
        follow_up_scheduled=result.get("follow_up_needed", False),
        status=result.get("status", "completed"),
    )

    # Persist for the Inbox UI
    save_processed_email(
        email_id=email_id,
        sender=email.sender,
        subject=email.subject,
        body=email.body,
        agent_response=response.model_dump(),
    )

    return response


# ── Processed emails (Inbox UI) ─────────────────────────────
@router.get("/emails", tags=["inbox"])
async def list_processed_emails():
    """Return all processed emails with agent output (most recent first)."""
    return {
        "total": get_email_count(),
        "emails": get_all_processed_emails(),
    }


@router.get("/emails/{email_id}", tags=["inbox"])
async def get_email_detail(email_id: str):
    """Return a single processed email with full agent output."""
    record = get_processed_email(email_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Email not found")
    return record


# ── Human review ─────────────────────────────────────────────
@router.get("/review-queue", tags=["human-review"])
async def list_review_queue():
    """Return all emails currently awaiting human review."""
    return get_review_queue()


@router.post("/review-decision", tags=["human-review"])
async def submit_review_decision(decision: HumanReviewDecision):
    """Submit a human reviewer's approval or revision."""
    item = resolve_review(
        email_id=decision.email_id,
        approved=decision.approved,
        notes=decision.notes,
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Email not found in review queue")
    return {"message": "Review recorded", "item": item}


# ── Follow-ups ───────────────────────────────────────────────
@router.get("/follow-ups", response_model=list[FollowUpRecord], tags=["follow-ups"])
async def list_follow_ups():
    """Return all pending follow-ups."""
    return get_pending_follow_ups()


@router.post("/follow-ups/complete", tags=["follow-ups"])
async def mark_follow_up_complete(email_id: str):
    """Mark a follow-up as completed."""
    ok = complete_follow_up(email_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Follow-up not found")
    return {"message": f"Follow-up for {email_id} marked complete"}


# ── Knowledge base management ────────────────────────────────
@router.post("/ingest-knowledge", tags=["knowledge-base"])
async def ingest_knowledge(force: bool = True):
    """Re-index the knowledge base from src/data/knowledge_base/.

    Query param `force` (default True) controls whether to rebuild when an index exists.
    """
    count = ingest_knowledge_base(force=force)
    return {"message": f"Indexed {count} document chunks", "chunks": count}
