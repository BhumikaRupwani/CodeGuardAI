import pytest

from ai_engine.rag.retriever import (
    load_knowledge,
    retrieve_knowledge,
)
from ai_engine.rag.hybrid_retriever import hybrid_search
from ai_engine.rag import hybrid_retriever
from ai_engine.rag import review_engine


def test_knowledge_base():
    entries = load_knowledge()
    assert len(entries) >= 8
    assert len({entry["id"] for entry in entries}) == len(entries)


@pytest.mark.parametrize("query, expected", [
    ("Hardcoded password", "CWE-798"),
    ("SQL injection", "CWE-89"),
    ("Unsafe shell execution", "CWE-78"),
    ("Cross-site scripting", "CWE-79"),
    ("Division by zero", "CWE-369"),
])
def test_keyword_retrieval(query, expected):
    results = retrieve_knowledge(query, top_k=1)
    assert results[0]["id"] == expected


def test_empty_hybrid_query():
    assert hybrid_search("") == []


def test_hybrid_ranking(monkeypatch):
    entry = next(
        item for item in load_knowledge()
        if item["id"] == "CWE-798"
    )

    monkeypatch.setattr(
        hybrid_retriever,
        "semantic_search",
        lambda *args, **kwargs: [
            {**entry, "semantic_score": 0.85}
        ]
    )

    results = hybrid_search("Hardcoded password", top_k=1)

    assert results[0]["id"] == "CWE-798"
    assert 0 <= results[0]["hybrid_score"] <= 1


def test_keyword_fallback(monkeypatch):
    def unavailable(*args, **kwargs):
        raise RuntimeError("Model unavailable")

    monkeypatch.setattr(
        review_engine,
        "hybrid_search",
        unavailable
    )

    results, method = review_engine.retrieve_context(
        "Hardcoded password"
    )

    assert method == "keyword"
    assert results[0]["id"] == "CWE-798"


def test_enriched_analysis(monkeypatch):
    monkeypatch.setattr(
        review_engine,
        "hybrid_search",
        lambda *args, **kwargs: []
    )

    result = review_engine.enrich_analysis({
        "issues": [
            {"message": "Division by zero"}
        ]
    })

    knowledge = result["issues"][0]["knowledge"]

    assert knowledge["cwe_id"] == "CWE-369"
    assert knowledge["impact"]
    assert knowledge["recommendation"]
    assert knowledge["reference"]
