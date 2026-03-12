"""Centralised prompt templates used by LangGraph nodes.

Keep every template as a plain string with {placeholders}.
Nodes will format them at runtime via `template.format(...)`.
"""

# ── 1. Classification ────────────────────────────────────────
CLASSIFY_EMAIL_TEMPLATE = """You are an expert customer-support email classifier.

Given the following customer email, perform these tasks:

1. **Category** – classify into exactly ONE:
   billing, technical_support, account, general_inquiry, complaint, feedback

2. **Sentiment** – determine the overall tone:
   positive, neutral, negative

3. **Priority** – assess urgency:
   low, medium, high, urgent

Email subject: {subject}
Email body:
{body}

⚠️ Respond ONLY with valid JSON (no markdown, no explanation):
{{"category": "...", "sentiment": "...", "priority": "..."}}
"""

# ── 2. Retrieval query generation ────────────────────────────
RETRIEVAL_QUERY_TEMPLATE = """You are a search-query optimiser for a customer-support knowledge base.

Based on the customer email below, generate a short, focused search query
(max 15 words) that will retrieve the most relevant help articles.

Email subject: {subject}
Email body:
{body}

Search query:"""

# ── 3. Response drafting ─────────────────────────────────────
GENERATE_REPLY_TEMPLATE = """You are a professional customer-support agent.

Use the retrieved knowledge-base context below to draft a helpful,
empathetic reply to the customer's email.

### Retrieved context
{context}

### Customer email
Subject: {subject}
Body:
{body}

### Guidelines
- Address the customer's issue directly.
- Be concise, clear, and polite.
- If the context does not contain enough information, acknowledge it
  and let the customer know the team will follow up.
- Do NOT fabricate policies or information.
- Sign off professionally.

Draft reply:"""

# ── 4. Quality / review check ────────────────────────────────
REVIEW_REPLY_TEMPLATE = """You are a senior customer-support quality reviewer.

Evaluate the draft reply below against three criteria:
1. **Accuracy** – does it correctly address the customer's issue?
2. **Tone** – is it professional, empathetic, and non-defensive?
3. **Completeness** – are all of the customer's questions answered?

### Customer email
Subject: {subject}
Body:
{body}

### Draft reply
{draft_reply}

⚠️ Respond ONLY with valid JSON (no markdown, no explanation):
If acceptable:  {{"approved": true, "feedback": ""}}
If NOT acceptable: {{"approved": false, "feedback": "<specific issues>"}}
"""
