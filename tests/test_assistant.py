import pytest
from fastapi.testclient import TestClient

from ai_engine.assistant.history import (
    sanitize_history,
    append_message
)
from ai_engine.assistant import engine
from ai_engine.assistant.knowledge import (
    build_knowledge_response
)
from backend.app.main import app


@pytest.fixture(autouse=True)
def mock_knowledge(monkeypatch):
    monkeypatch.setattr(
        engine,
        "retrieve_assistant_knowledge",
        lambda *args: [{
            "id": "CWE-89",
            "title": "SQL Injection",
            "description": "Unsafe database query.",
            "impact": "Unauthorized database access.",
            "recommendation": "Use parameterized queries."
        }]
    )


def test_empty_question():
    assert engine.ask_assistant("")["status"] == "empty_question"


def test_large_question():
    assert engine.ask_assistant("x" * 4001)["status"] == "input_too_large"


def test_large_code():
    result = engine.ask_assistant("Review code", code="x" * 20001)
    assert result["status"] == "input_too_large"


def test_invalid_history():
    assert sanitize_history(None) == []


def test_invalid_role():
    assert sanitize_history([
        {"role": "system", "content": "Invalid"}
    ]) == []


def test_history_limit():
    history = [
        {"role": "user", "content": "Hello"}
        for _ in range(20)
    ]
    assert len(sanitize_history(history)) == 12


def test_message_length():
    history = append_message([], "user", "x" * 5000)
    assert len(history[0]["content"]) == 4000


def test_knowledge_response():
    result = engine.ask_assistant("Explain SQL injection")
    assert result["source"] == "knowledge_base"
    assert "SQL Injection" in result["answer"]


def test_security_references():
    result = engine.ask_assistant("SQL injection")
    assert result["references"][0]["cwe_id"] == "CWE-89"


def test_conversation_history():
    result = engine.ask_assistant("SQL injection")
    assert len(result["history"]) == 2
    assert result["history"][0]["role"] == "user"
    assert result["history"][1]["role"] == "assistant"


def test_no_knowledge():
    assert build_knowledge_response("Unknown", [])


def test_ai_success(monkeypatch):
    monkeypatch.setattr(
        engine,
        "generate_response",
        lambda *args: "Use parameterized queries."
    )
    result = engine.ask_assistant("SQL injection", use_ai=True)
    assert result["source"] == "generative_ai"


def test_ai_fallback(monkeypatch):
    monkeypatch.setattr(
        engine,
        "generate_response",
        lambda *args: None
    )
    result = engine.ask_assistant("SQL injection", use_ai=True)
    assert result["source"] == "knowledge_base"


def test_ai_privacy_default(monkeypatch):
    def unexpected_call(*args):
        pytest.fail("External AI called without consent")

    monkeypatch.setattr(
        engine,
        "generate_response",
        unexpected_call
    )
    engine.ask_assistant("SQL injection")


def test_assistant_endpoint():
    client = TestClient(app)
    response = client.post(
        "/api/v1/assistant/chat",
        json={"question": "SQL injection"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_api_input_validation():
    client = TestClient(app)
    response = client.post(
        "/api/v1/assistant/chat",
        json={"question": "x" * 4001}
    )
    assert response.status_code == 422
