"""Tests for service-layer modules."""

import pytest
from src.services.email_service import send_reply, get_outbox, add_to_inbox, fetch_incoming_emails
from src.services.follow_up_service import schedule_follow_up, get_pending_follow_ups, complete_follow_up
from src.services.human_review_service import enqueue_for_review, get_review_queue, resolve_review
from src.utils.helpers import safe_parse_json, truncate, sanitise_email_body


# ── Email service ────────────────────────────────────────────
def test_send_reply_adds_to_outbox():
    send_reply("a@b.com", "Re: Test", "Hello!")
    outbox = get_outbox()
    assert any(item["to"] == "a@b.com" for item in outbox)


def test_inbox_round_trip():
    add_to_inbox("user@test.com", "Help", "Need help")
    emails = fetch_incoming_emails()
    assert any(e["sender"] == "user@test.com" for e in emails)


# ── Follow-up service ───────────────────────────────────────
def test_follow_up_lifecycle():
    schedule_follow_up("fu-001", "x@y.com", "Issue", "2026-03-15", "auto")
    pending = get_pending_follow_ups()
    assert any(f["email_id"] == "fu-001" for f in pending)

    complete_follow_up("fu-001")
    pending = get_pending_follow_ups()
    assert not any(f["email_id"] == "fu-001" for f in pending)


# ── Human review service ────────────────────────────────────
def test_review_queue_lifecycle():
    enqueue_for_review("hr-001", "c@d.com", "Subj", "Body", "complaint", "high", "Draft", "urgent")
    queue = get_review_queue()
    assert any(item["email_id"] == "hr-001" for item in queue)

    resolve_review("hr-001", approved=True, notes="Looks good")
    queue = get_review_queue()
    assert not any(item["email_id"] == "hr-001" for item in queue)


# ── Helpers ──────────────────────────────────────────────────
def test_safe_parse_json_plain():
    assert safe_parse_json('{"a": 1}') == {"a": 1}


def test_safe_parse_json_markdown_fenced():
    text = '```json\n{"category": "billing"}\n```'
    assert safe_parse_json(text) == {"category": "billing"}


def test_safe_parse_json_garbage():
    assert safe_parse_json("not json at all") == {}


def test_truncate():
    assert truncate("hello", 3) == "he…"
    assert truncate("hi", 10) == "hi"


def test_sanitise_email_body():
    dirty = "Hello\n\n\n\n\nWorld"
    assert sanitise_email_body(dirty) == "Hello\n\nWorld"
