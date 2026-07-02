from __future__ import annotations

import logging

from app.agents.rules import latest_human_text
from app.agents.state import AgentState
from app.core.logging import get_logger, log_event
from app.services.retrieval_service import retrieve_context

logger = get_logger(__name__)


def retrieval_node(state: AgentState) -> dict:
    db = state["db"]
    messages = state.get("messages", [])
    query = latest_human_text(messages) or state.get("latest_user_message") or ""

    category = state.get("case_category")
    if not category and state.get("intent") == "document_generation":
        category = state.get("template_slug")

    log_event(logger, logging.INFO, "rag_node_triggered", query=query[:60], category=category)
    
    retrieved = retrieve_context(db, query, category=category, limit=3)
    
    log_event(logger, logging.INFO, "rag_node_completed", chunk_count=len(retrieved))
    
    return {"retrieved_context": retrieved}
