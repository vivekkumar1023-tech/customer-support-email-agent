"""Tests for the FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


# ── Health ───────────────────────────────────────────────────
def test_health_check():
    """GET /api/v1/health should return 200 with status ok."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


# ── Process email ────────────────────────────────────────────
def test_process_email_returns_full_response():
    """POST /api/v1/process-email should return a complete AgentResponse."""
    payload = {
        "sender": "customer@example.com",
        "subject": "Cannot log in to my account",
        "body": "Hi, I've been unable to log in since yesterday. Please help.",
    }
    response = client.post("/api/v1/process-email", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "email_id" in data
    assert "reply_body" in data
    assert "category" in data
    assert "sentiment" in data
    assert "priority" in data
    assert "status" in data


def test_process_email_validation_error():
    """Missing required fields should return 422."""
    response = client.post("/api/v1/process-email", json={"sender": "a@b.com"})
    assert response.status_code == 422


# ── Review queue ─────────────────────────────────────────────
def test_review_queue_returns_list():
    """GET /api/v1/review-queue should return a list."""
    response = client.get("/api/v1/review-queue")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


# ── Follow-ups ───────────────────────────────────────────────
def test_follow_ups_returns_list():
    """GET /api/v1/follow-ups should return a list."""
    response = client.get("/api/v1/follow-ups")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
