import json
import pytest

from ai_engine.code_review.llm_config import get_llm_config
from ai_engine.code_review.response_validator import validate_ai_response
from ai_engine.code_review import generative_engine
from backend.app.api.analysis import AnalysisRequest, analyze_code


@pytest.fixture(autouse=True)
def disable_external_ai(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "false")


def sample_response():
    return {
        "summary": "Security review completed.",
        "risk_level": "high",
        "findings": [],
        "best_practices": ["Avoid hardcoded credentials."]
    }


def test_ai_disabled_by_default():
    assert get_llm_config().enabled is False


def test_valid_response():
    result = validate_ai_response(
        json.dumps(sample_response())
    )
    assert result["risk_level"] == "high"


def test_invalid_json():
    assert validate_ai_response("invalid JSON") is None


def test_missing_fields():
    assert validate_ai_response("{}") is None


def test_invalid_risk_level():
    data = sample_response()
    data["risk_level"] = "unknown"
    assert validate_ai_response(json.dumps(data)) is None


def test_markdown_json():
    response = "```json\n" + json.dumps(sample_response()) + "\n```"
    assert validate_ai_response(response) is not None


def test_disabled_ai_review():
    result = generative_engine.generate_ai_review(
        "print('Hello')", "python", {}
    )
    assert result["status"] == "disabled"


def test_empty_source(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "true")

    result = generative_engine.generate_ai_review(
        "", "python", {}
    )
    assert result["status"] == "empty_input"


def test_large_source(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "true")

    result = generative_engine.generate_ai_review(
        "x" * 20001, "python", {}
    )
    assert result["status"] == "input_too_large"


def test_successful_ai_review(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "true")

    monkeypatch.setattr(
        generative_engine,
        "generate_response",
        lambda *args: json.dumps(sample_response())
    )

    result = generative_engine.generate_ai_review(
        "print('Hello')", "python", {}
    )

    assert result["status"] == "success"
    assert result["source"] == "generative_ai"


def test_provider_failure(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "true")

    def fail(*args):
        raise RuntimeError("Provider unavailable")

    monkeypatch.setattr(
        generative_engine,
        "generate_response",
        fail
    )

    result = generative_engine.generate_ai_review(
        "print('Hello')", "python", {}
    )

    assert result["status"] == "unavailable"
    assert result["source"] == "static_analysis"


def test_invalid_provider_response(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "true")

    monkeypatch.setattr(
        generative_engine,
        "generate_response",
        lambda *args: "invalid response"
    )

    result = generative_engine.generate_ai_review(
        "print('Hello')", "python", {}
    )

    assert result["status"] == "unavailable"


def test_api_default_privacy():
    result = analyze_code(
        AnalysisRequest(code="x = 1", language="python")
    )
    assert "ai_review" not in result


def test_api_optional_ai_review():
    result = analyze_code(
        AnalysisRequest(
            code="x = 1",
            language="python",
            ai_review=True
        )
    )

    assert result["ai_review"]["status"] == "disabled"
