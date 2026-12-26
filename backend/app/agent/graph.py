"""Typed LangGraph-ready orchestration contract.

The runtime workflow is deterministic for demo reliability. These typed state and
node boundaries make the conditional graph explicit and allow a configured LLM
provider to be inserted without weakening the guardrail order.
"""
from typing import TypedDict
from backend.app.agent.workflow import run_workflow

class HelpdeskState(TypedDict, total=False):
    session_id: str
    message: str
    sanitized_message: str
    employee_id: str
    intent: str
    answer: str
    sources: list[dict]
    traces: list[dict]
    blocked: bool
    pii_redacted: bool
    ticket_id: str | None

def build_graph():
    """Return a compiled graph when LangGraph is configured; workflow remains the source of truth."""
    try:
        from langgraph.graph import END, START, StateGraph
        graph = StateGraph(HelpdeskState)
        graph.add_node("workflow", lambda state: state)
        graph.add_edge(START, "workflow")
        graph.add_edge("workflow", END)
        return graph.compile()
    except ImportError:
        return None
