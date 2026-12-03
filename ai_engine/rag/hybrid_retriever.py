from ai_engine.rag.retriever import retrieve_knowledge
from ai_engine.embeddings.semantic_engine import semantic_search


def hybrid_search(query, top_k=3):
    if not query.strip() or top_k <= 0:
        return []

    keyword_results = retrieve_knowledge(query, top_k=8)
    semantic_results = semantic_search(query, top_k=8)

    combined = {}

    max_keyword = max(
        (item["relevance_score"] for item in keyword_results),
        default=1
    )

    for item in keyword_results:
        combined[item["id"]] = {
            **item,
            "keyword_score": item["relevance_score"] / max_keyword,
            "semantic_score": 0.0
        }

    for item in semantic_results:
        if item["id"] not in combined:
            combined[item["id"]] = {
                **item,
                "keyword_score": 0.0
            }

        combined[item["id"]]["semantic_score"] = item["semantic_score"]

    for item in combined.values():
        item["hybrid_score"] = round(
            0.4 * item["keyword_score"]
            + 0.6 * item["semantic_score"],
            4
        )

    return sorted(
        combined.values(),
        key=lambda item: item["hybrid_score"],
        reverse=True
    )[:top_k]
