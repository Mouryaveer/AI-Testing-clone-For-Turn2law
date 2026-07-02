from langchain_core.messages import HumanMessage

from app.agents.nodes import retrieval as retrieval_node_module
from app.agents.nodes.retrieval import retrieval_node
from app.models.core import LegalKnowledge
from app.services import retrieval_service


class FakeScalarResult:
    def __init__(self, items):
        self._items = items

    def __iter__(self):
        return iter(self._items)


class FakeDb:
    def __init__(self, items):
        self.items = items

    def scalars(self, _stmt):
        return FakeScalarResult(self.items)


def test_retrieve_context_keyword_fallback_returns_matching_chunk(monkeypatch) -> None:
    monkeypatch.setattr(retrieval_service, "get_query_embedding", lambda _query: None)
    db = FakeDb(
        [
            LegalKnowledge(title="Tenant eviction rights", content="A landlord must serve a valid eviction notice.", category="rental"),
            LegalKnowledge(title="Trade secrets", content="NDAs protect confidential information.", category="nda"),
        ]
    )

    results = retrieval_service.retrieve_context(db, "landlord eviction notice", limit=1)

    assert results == ["A landlord must serve a valid eviction notice."]


def test_retrieval_node_uses_latest_human_message(monkeypatch) -> None:
    calls = {}

    def fake_retrieve_context(db, query, *, category=None, limit=3):
        calls["db"] = db
        calls["query"] = query
        calls["category"] = category
        calls["limit"] = limit
        return ["retrieved chunk"]

    monkeypatch.setattr(retrieval_node_module, "retrieve_context", fake_retrieve_context)

    result = retrieval_node(
        {
            "db": object(),
            "intent": "legal_guidance",
            "case_category": "employment",
            "messages": [HumanMessage(content="What can I do about unpaid salary?")],
        }
    )

    assert result == {"retrieved_context": ["retrieved chunk"]}
    assert calls["query"] == "What can I do about unpaid salary?"
    assert calls["category"] == "employment"
    assert calls["limit"] == 3
