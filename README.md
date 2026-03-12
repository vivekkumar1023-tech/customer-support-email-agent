# 📧 Customer Support Email Agent

A **LangGraph**-powered agent that reads incoming customer-support emails, classifies their intent, searches a knowledge base for relevant information, drafts a professional reply, routes complex or urgent cases for human review, sends the final reply, and schedules follow-ups — all exposed through a **FastAPI** REST API.

---

## 🏗️ Project Structure

```
customer support email agent/
├── .env                        # Environment variables
├── .gitignore
├── requirements.txt            # Python dependencies
├── README.md
│
├── src/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry-point
│   │
│   ├── api/                    # REST API layer
│   │   ├── __init__.py
│   │   ├── routes.py           # All endpoint definitions
│   │   └── dependencies.py     # Dependency injection helpers
│   │
│   ├── graph/                  # LangGraph workflow
│   │   ├── __init__.py
│   │   ├── state.py            # Shared graph state (TypedDict)
│   │   └── workflow.py         # Graph construction & compilation
│   │
│   ├── nodes/                  # Individual graph nodes
│   │   ├── __init__.py
│   │   ├── classifier.py       # Email classification (intent, sentiment, priority)
│   │   ├── retriever.py        # FAISS knowledge-base retrieval
│   │   ├── generator.py        # LLM-powered reply drafting
│   │   ├── reviewer.py         # Review gate + human review node
│   │   └── sender.py           # Reply delivery + follow-up scheduling
│   │
│   ├── services/               # Business logic & integrations
│   │   ├── __init__.py
│   │   ├── llm_service.py      # Ollama / ChatOllama wrapper
│   │   ├── vector_store.py     # FAISS load / save / query
│   │   ├── knowledge_base.py   # Document ingestion into FAISS
│   │   ├── email_service.py    # Email fetch / send (in-memory stub)
│   │   ├── human_review_service.py  # Human review queue
│   │   └── follow_up_service.py     # Follow-up scheduling
│   │
│   ├── prompts/                # Prompt templates
│   │   ├── __init__.py
│   │   └── templates.py        # All LLM prompt strings
│   │
│   ├── schemas/                # Pydantic models
│   │   ├── __init__.py
│   │   ├── email.py            # EmailInput, EmailMetadata, EmailRecord
│   │   └── response.py         # AgentResponse, HumanReviewDecision, FollowUpRecord, etc.
│   │
│   ├── core/                   # App-wide configuration
│   │   ├── __init__.py
│   │   ├── config.py           # Settings (pydantic-settings)
│   │   └── logging.py          # Logger factory
│   │
│   ├── utils/                  # Shared helpers
│   │   ├── __init__.py
│   │   └── helpers.py          # JSON parsing, text truncation, sanitisation
│   │
│   └── data/
│       ├── .gitkeep
│       └── knowledge_base/     # Source documents for FAISS indexing
│           ├── billing.txt
│           ├── technical_support.txt
│           ├── account.txt
│           └── general_policies.txt
│
└── tests/
    ├── __init__.py
    ├── test_api.py             # API endpoint tests
    ├── test_graph.py           # Workflow integration tests
    ├── test_nodes.py           # Unit tests for each node
    └── test_services.py        # Service-layer & helper tests
```

---

## ⚙️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent orchestration | **LangGraph** |
| LLM framework | **LangChain** + **langchain-ollama** |
| Local LLM | **Ollama** (e.g. `llama3`) |
| Vector store | **FAISS** (via `langchain-community`) |
| API | **FastAPI** + **Uvicorn** |
| Validation | **Pydantic v2** |
| Python | **3.12** |

---

## 🚀 Quick Start

### 1. Prerequisites

- **Python 3.12**
- **Ollama** running locally with a model pulled (e.g. `ollama pull llama3`)

### 2. Create virtual environment

```bash
python3.12 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

Edit the `.env` file as needed. The defaults work for a standard local Ollama setup.

### 5. Ingest the knowledge base

Build the FAISS index from the sample documents:

```bash
# Via the API (once the server is running):
curl -X POST http://localhost:8000/api/v1/ingest-knowledge

# Or via Python:
python -c "from src.services.knowledge_base import ingest_knowledge_base; print(ingest_knowledge_base())"
```

### 6. Run the API server

```bash
uvicorn src.main:app --reload
```

The API will be available at **http://localhost:8000**.  
Interactive docs at **http://localhost:8000/docs**.

### 7. Run tests

```bash
pytest tests/ -v
```

---

## 🔀 Agent Workflow

```
┌───────────┐    ┌───────────┐    ┌───────────┐    ┌─────────────┐
│  Classify  │──▶│  Retrieve  │──▶│  Generate  │──▶│ Review Gate  │
│   Email    │    │  Context   │    │   Reply    │    │             │
└───────────┘    └───────────┘    └───────────┘    └──────┬──────┘
                                                          │
                                          ┌───────────────┼───────────────┐
                                          ▼                               ▼
                                  ┌──────────────┐               ┌──────────────┐
                                  │ Human Review  │               │  Send Reply   │
                                  │   (flagged)   │               │ + Follow-up   │
                                  └───────┬──────┘               └──────────────┘
                                          │                               ▲
                                          └───────────────────────────────┘
```

### Step-by-step:

1. **Classify** — LLM classifies the email's intent category, sentiment, and priority.
2. **Retrieve** — Generates an optimised search query, then queries the FAISS knowledge base for the top-4 relevant documents.
3. **Generate** — Drafts a professional, empathetic reply using the retrieved context.
4. **Review Gate** — Applies rules (urgent? complaint? negative sentiment?) and an LLM quality check. Routes to human review or auto-approves.
5. **Human Review** *(conditional)* — Holds the draft for human approval. Currently auto-approves for end-to-end testability; swap with a real review queue in production.
6. **Send Reply + Follow-up** — Delivers the final reply via the email service. Schedules a follow-up for categories like billing, technical_support, and complaints.

---

## 📡 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET`  | `/api/v1/health` | Health check |
| `POST` | `/api/v1/process-email` | Run the full agent pipeline on an email |
| `GET`  | `/api/v1/review-queue` | List emails awaiting human review |
| `POST` | `/api/v1/review-decision` | Submit a human reviewer's decision |
| `GET`  | `/api/v1/follow-ups` | List pending follow-ups |
| `POST` | `/api/v1/follow-ups/complete` | Mark a follow-up as done |
| `POST` | `/api/v1/ingest-knowledge` | Rebuild the FAISS index from knowledge-base docs |

### Example request

```bash
curl -X POST http://localhost:8000/api/v1/process-email \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "customer@example.com",
    "subject": "Cannot log in",
    "body": "I have been unable to log in since yesterday. I tried resetting my password but never received the email."
  }'
```

### Example response

```json
{
  "email_id": "a1b2c3d4-...",
  "reply_body": "Dear Customer, thank you for reaching out...",
  "category": "technical_support",
  "sentiment": "negative",
  "priority": "high",
  "requires_human_review": true,
  "follow_up_scheduled": true,
  "status": "follow_up_scheduled"
}
```

---

## 📝 License

MIT
