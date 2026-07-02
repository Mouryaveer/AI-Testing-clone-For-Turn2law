from langchain_core.messages import HumanMessage

from app.agents.nodes.intent import detect_intent
from app.agents.nodes.reasoning import legal_reasoning_node
from app.agents.nodes.response import response_node
from app.services.llm_service import GeminiLLMService, llm_service


def test_record_runtime_issue_classifies_quota_errors() -> None:
    service = GeminiLLMService()

    issue = service._record_runtime_issue(
        model_name="gemini-2.5-flash",
        error=Exception("429 RESOURCE_EXHAUSTED: quota exceeded for this model"),
    )

    assert issue["code"] == "quota_exhausted"
    assert "quota" in issue["summary"].lower()
    assert "rate-limit error" in issue["reasoning_point"]


def test_legal_reasoning_returns_ai_error_for_known_llm_failure(monkeypatch) -> None:
    monkeypatch.setattr(llm_service, "_configuration_issue", lambda: None)

    def fail_if_called(*args, **kwargs):
        raise AssertionError("legal_reasoning_node should not make another Gemini call")

    monkeypatch.setattr(llm_service, "invoke_structured", fail_if_called)

    result = legal_reasoning_node(
        {
            "messages": [HumanMessage(content="what is section 420")],
            "jurisdiction": "India",
            "intent": "legal_question",
            "llm_failure_reason": "api_key_invalid",
            "llm_failure_message": "Gemini rejected the configured API key.",
            "llm_failure_point": "Gemini returned an invalid API key or authentication error for the configured key.",
            "llm_failure_detail": "400 INVALID_ARGUMENT",
            "llm_failure_next_steps": [
                "Replace `GOOGLE_AI_API_KEY` in `apps/api/.env` with a valid Google AI Studio key.",
            ],
        }
    )

    assert result["response_type"] == "error"
    assert result["error"] == "AI service temporarily unavailable. Please retry."


def test_invalid_key_errors_are_classified_explicitly() -> None:
    service = GeminiLLMService()

    issue = service._record_runtime_issue(
        model_name="gemini-2.5-flash",
        error=Exception("400 INVALID_ARGUMENT. API key not valid. Please pass a valid API key."),
    )

    assert issue["code"] == "api_key_invalid"
    assert "rejected the configured api key" in issue["summary"].lower()


def test_simple_greeting_bypasses_llm(monkeypatch) -> None:
    def fail_if_called(*args, **kwargs):
        raise AssertionError("greetings should not call Gemini")

    monkeypatch.setattr(llm_service, "invoke_structured", fail_if_called)

    state = {"messages": [HumanMessage(content="hi")]}
    intent = detect_intent(state)
    result = legal_reasoning_node(
        {
            "messages": [HumanMessage(content="hi")],
            "jurisdiction": "India",
            **intent,
        }
    )

    assert intent["action"] == "greeting"
    assert "## Overview" in result["reasoning_summary"]
    assert result["action"] == "greeting"


def test_invoke_structured_falls_back_to_plain_json(monkeypatch) -> None:
    service = GeminiLLMService()
    monkeypatch.setattr(service, "_configuration_issue", lambda: None)

    class FakeResponse:
        def __init__(self, text: str) -> None:
            self.text = text

    class FakeModels:
        def generate_content(self, **kwargs):
            config = kwargs.get("config")
            if getattr(config, "response_json_schema", None):
                raise Exception("structured outputs temporarily unavailable")
            return FakeResponse('{"ok": true}')

    class FakeClient:
        def __init__(self) -> None:
            self.models = FakeModels()

    monkeypatch.setattr(service, "_build_client", lambda: FakeClient())

    schema = {
        "title": "Ping",
        "type": "object",
        "properties": {"ok": {"type": "boolean"}},
        "required": ["ok"],
        "additionalProperties": False,
    }

    result = service.invoke_structured(
        system_prompt="Return JSON only.",
        user_prompt="Return ok=true.",
        schema=schema,
        temperature=0.0,
    )

    assert result == {"ok": True}
    assert service.current_issue() is None


def test_response_node_uses_strict_question_shape() -> None:
    payload = response_node({"response_type": "question", "follow_up_questions": ["What is the name of Party A?"]})
    assert payload["response_payload"] == {
        "type": "question",
        "questions": ["What is the name of Party A?"],
    }
