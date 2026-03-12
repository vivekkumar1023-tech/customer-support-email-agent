"""LangGraph workflow – assembles nodes into a compiled graph.

Flow:
  1. classify     → categorise, detect sentiment & priority
  2. retrieve     → search FAISS knowledge base for relevant context
  3. generate     → draft a reply using the LLM + context
  4. review_gate  → decide if human review is needed
     ├── (needs_human_review)  → human_review  → send_reply
     └── (auto_approved)       → send_reply
  5. send_reply   → deliver the final reply + schedule follow-up
"""

from langgraph.graph import StateGraph, END
from src.graph.state import EmailState


# ── Conditional edge: does the email need human review? ──────
def _route_after_review_gate(state: EmailState) -> str:
    """Return the next node name based on whether human review is required."""
    if state.get("requires_human_review", False):
        return "human_review"
    return "send_reply"


def build_graph() -> StateGraph:
    """Construct and return the compiled LangGraph workflow."""

    from src.nodes.classifier import classify_node
    from src.nodes.retriever import retrieve_node
    from src.nodes.generator import generate_node
    from src.nodes.reviewer import review_gate_node, human_review_node
    from src.nodes.sender import send_reply_node

    graph = StateGraph(EmailState)

    # ── Register nodes ───────────────────────────────────────
    graph.add_node("classify", classify_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("generate", generate_node)
    graph.add_node("review_gate", review_gate_node)
    graph.add_node("human_review", human_review_node)
    graph.add_node("send_reply", send_reply_node)

    # ── Linear edges ─────────────────────────────────────────
    graph.set_entry_point("classify")
    graph.add_edge("classify", "retrieve")
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", "review_gate")

    # ── Conditional branch after review gate ─────────────────
    graph.add_conditional_edges(
        "review_gate",
        _route_after_review_gate,
        {
            "human_review": "human_review",
            "send_reply": "send_reply",
        },
    )

    graph.add_edge("human_review", "send_reply")
    graph.add_edge("send_reply", END)

    return graph.compile()
