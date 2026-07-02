from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from app.agents.nodes.clause import select_clauses
from app.agents.nodes.extraction import extract_data, missing_info_handler, resolve_document_template
from app.agents.nodes.intent import detect_intent
from app.agents.nodes.pdf_tool import generate_pdf
from app.agents.nodes.persistence import persistence_node
from app.agents.nodes.reasoning import legal_reasoning_node
from app.agents.nodes.retrieval import retrieval_node
from app.agents.nodes.response import response_node
from app.agents.nodes.template import render_template
from app.agents.state import AgentState


def route_intent(state: AgentState) -> str:
    return "resolve_template" if state.get("intent") == "document_generation" else "legal_reasoning"


def route_template(state: AgentState) -> str:
    return "persistence" if state.get("error") else "extraction"


def route_missing_fields(state: AgentState) -> str:
    return "missing_info" if state.get("missing_fields") else "clause_selection"


graph = StateGraph(AgentState)
graph.add_node("intent_detection", detect_intent)
graph.add_node("retrieval", retrieval_node)
graph.add_node("resolve_template", resolve_document_template)
graph.add_node("extraction", extract_data)
graph.add_node("missing_info", missing_info_handler)
graph.add_node("legal_reasoning", legal_reasoning_node)
graph.add_node("clause_selection", select_clauses)
graph.add_node("template_engine", render_template)
graph.add_node("pdf_generation", generate_pdf)
graph.add_node("persistence", persistence_node)
graph.add_node("response", response_node)

graph.add_edge(START, "intent_detection")
graph.add_conditional_edges(
    "retrieval",
    route_intent,
    {
        "resolve_template": "resolve_template",
        "legal_reasoning": "legal_reasoning",
    },
)
graph.add_edge("intent_detection", "retrieval")
graph.add_conditional_edges(
    "resolve_template",
    route_template,
    {
        "extraction": "extraction",
        "persistence": "persistence",
    },
)
graph.add_conditional_edges(
    "extraction",
    route_missing_fields,
    {
        "missing_info": "missing_info",
        "clause_selection": "clause_selection",
    },
)
graph.add_edge("missing_info", "persistence")
graph.add_edge("legal_reasoning", "persistence")
graph.add_edge("clause_selection", "template_engine")
graph.add_edge("template_engine", "pdf_generation")
graph.add_edge("pdf_generation", "persistence")
graph.add_edge("persistence", "response")
graph.add_edge("response", END)

legal_agent_app = graph.compile()
