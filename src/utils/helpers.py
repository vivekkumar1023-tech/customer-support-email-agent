"""Miscellaneous helper functions."""

import json
import re


def safe_parse_json(text: str) -> dict:
    """Attempt to parse JSON from an LLM response string.

    Handles cases where the LLM wraps JSON in markdown code fences
    or adds preamble text before the actual JSON object.
    Returns an empty dict on failure so callers don't crash.
    """
    if not text:
        return {}

    # Strip markdown code fences (```json ... ``` or ``` ... ```)
    cleaned = re.sub(r"```(?:json)?\s*", "", text).strip()
    cleaned = re.sub(r"```\s*$", "", cleaned).strip()

    # Try parsing the cleaned text directly
    try:
        return json.loads(cleaned)
    except (json.JSONDecodeError, TypeError):
        pass

    # Try to find the first JSON object in the text
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except (json.JSONDecodeError, TypeError):
            pass

    return {}


def truncate(text: str, max_length: int = 500) -> str:
    """Truncate text to *max_length* characters, appending '…' if trimmed."""
    if len(text) <= max_length:
        return text
    return text[: max_length - 1] + "…"


def sanitise_email_body(body: str) -> str:
    """Light cleanup of an email body before sending it to the LLM."""
    # Collapse excessive whitespace / blank lines
    body = re.sub(r"\n{3,}", "\n\n", body)
    return body.strip()
