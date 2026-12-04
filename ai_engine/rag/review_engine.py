import logging

from ai_engine.rag.retriever import retrieve_knowledge
from ai_engine.rag.hybrid_retriever import hybrid_search

logger = logging.getLogger(__name__)


def retrieve_context(message):
    try:
        matches = hybrid_search(message, top_k=1)

        if matches and matches[0]["hybrid_score"] >= 0.40:
            return matches, "hybrid"

    except Exception as error:
        logger.warning("Semantic retrieval unavailable: %s", error)

    return retrieve_knowledge(message, top_k=1), "keyword"


def enrich_analysis(result: dict) -> dict:
    context_cache = {}

    for issue in result.get("issues", []):
        message = issue.get("message", "")

        if message not in context_cache:
            context_cache[message] = retrieve_context(message)

        matches, method = context_cache[message]

        if matches:
            knowledge = matches[0]

            issue["knowledge"] = {
                "cwe_id": knowledge["id"],
                "title": knowledge["title"],
                "explanation": knowledge["description"],
                "impact": knowledge["impact"],
                "recommendation": knowledge["recommendation"],
                "retrieval_method": method,
                "hybrid_score": knowledge.get("hybrid_score"),
                "reference": (
                    "https://cwe.mitre.org/data/definitions/"
                    + knowledge["id"].split("-")[1]
                    + ".html"
                ),
            }
        else:
            issue["knowledge"] = None

    return result
