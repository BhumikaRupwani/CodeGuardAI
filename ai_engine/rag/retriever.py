import json
import re
from pathlib import Path
from functools import lru_cache


KNOWLEDGE_PATH = Path(__file__).with_name(
    "knowledge_base.json"
)


@lru_cache(maxsize=1)
def load_knowledge():
    with KNOWLEDGE_PATH.open(encoding="utf-8") as file:
        return json.load(file)


def retrieve_knowledge(query: str, top_k: int = 3):
    query = query.lower()
    results = []

    for entry in load_knowledge():
        score = 0

        for keyword in entry["keywords"]:
            pattern = (
                r"(?<!\w)"
                + re.escape(keyword.lower())
                + r"(?!\w)"
            )

            if re.search(pattern, query):
                score += 1

        if entry["title"].lower() in query:
            score += 5

        if score > 0:
            results.append({
                **entry,
                "relevance_score": score
            })

    results.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    return results[:max(0, top_k)]
