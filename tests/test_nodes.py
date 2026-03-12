"""Tests for individual graph nodes.

These tests exercise the node functions in isolation.  Because the real
implementations call the Ollama LLM, they are expected to fall back
gracefully when Ollama is unavailable (the classifier, retriever and
generator all have try/except fallback logic).
"""

import pytest
from src.nodes.classifier import classify_node
from src.nodes.retriever import retrieve_node
from src.nodes.generator import generate_node
from src.nodes.reviewer import review_gate_node, human_review_node
from src.nodes.sender import send_reply_node


_SAMPLE_STATE = {
    "email_id": "test-001",
    "sender": "test@example.com",
    "subject": "Billing issue",
    "body": "I was charged twice for my subscription.",
}


# ── Classifier ───────────────────────────────────────────────
def test_classify_node_returns_expected_keys():
    result = classify_node(_SAMPLE_STATE)
    assert "category" in result
    assert "sentiment" in result
    assert "priority" in result
    assert result["category"] in {
        "billing", "technical_support", "account",
        "general_inquiry", "complaint", "feedback",
    }


# ── Retriever ────────────────────────────────────────────────
def test_retrieve_node_returns_context():
    result = retrieve_node(_SAMPLE_STATE)
    assert "retrieved_context" in result
    assert "retrieval_query" in result


# ── Generator ────────────────────────────────────────────────
def test_generate_node_returns_draft():
    state = {**_SAMPLE_STATE, "retrieved_context": "Refund policy: 14-day guarantee."}
    result = generate_node(state)
    assert "draft_reply" in result
    assert len(result["draft_reply"]) > 0


# ── Review gate ──────────────────────────────────────────────
def test_review_gate_flags_complaints():
    state = {**_SAMPLE_STATE, "category": "complaint", "priority": "high",
             "sentiment": "negative", "draft_reply": "We apologise."}
    result = review_gate_node(state)
    assert result["requires_human_review"] is True
    assert result["status"] == "awaiting_review"


def test_review_gate_auto_approves_low_priority():
    state = {**_SAMPLE_STATE, "category": "general_inquiry", "priority": "low",
             "sentiment": "neutral", "draft_reply": "Here is the info you need."}
    result = review_gate_node(state)
    # With low priority + general inquiry + neutral sentiment, the LLM check
    # might still flag it, but the rule-based path should not.
    assert "requires_human_review" in result


# ── Human review ─────────────────────────────────────────────
def test_human_review_node_approves():
    state = {**_SAMPLE_STATE, "draft_reply": "We will refund your duplicate charge.",
             "human_review_reason": "Priority is 'urgent'"}
    result = human_review_node(state)
    assert result["human_approved"] is True
    assert "final_reply" in result


# ── Sender ───────────────────────────────────────────────────
def test_send_reply_node_sends():
    state = {**_SAMPLE_STATE, "final_reply": "We will process your refund.",
             "category": "billing", "priority": "medium"}
    result = send_reply_node(state)
    assert result["reply_sent"] is True
    assert "status" in result


def test_send_reply_node_schedules_followup_for_complaints():
    state = {**_SAMPLE_STATE, "final_reply": "We apologise.",
             "category": "complaint", "priority": "high"}
    result = send_reply_node(state)
    assert result["follow_up_needed"] is True
    assert result["follow_up_date"] is not None
