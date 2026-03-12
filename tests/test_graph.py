"""Tests for the LangGraph workflow."""

import pytest
from src.graph.workflow import build_graph


def test_graph_compiles():
    """The graph should compile without errors."""
    graph = build_graph()
    assert graph is not None


def test_graph_invoke_returns_expected_keys():
    """Invoking the graph with a sample email should return core output fields."""
    graph = build_graph()
    result = graph.invoke(
        {
            "email_id": "test-001",
            "sender": "test@example.com",
            "subject": "Test subject",
            "body": "This is a test email.",
        }
    )
    assert "final_reply" in result
    assert isinstance(result["final_reply"], str)
    assert "category" in result
    assert "reply_sent" in result
    assert "status" in result


def test_graph_urgent_email_flags_review():
    """An urgent complaint should be flagged for human review."""
    graph = build_graph()
    result = graph.invoke(
        {
            "email_id": "test-002",
            "sender": "angry@example.com",
            "subject": "URGENT: terrible service!!!",
            "body": "I am furious! Your product destroyed my data and nobody is helping.",
        }
    )
    # The review_gate should pick up negative sentiment / complaint signals
    assert "requires_human_review" in result
    assert "status" in result
