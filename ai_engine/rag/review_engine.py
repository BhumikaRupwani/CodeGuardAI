from ai_engine.rag.retriever import retrieve_knowledge


def enrich_analysis(result: dict) -> dict:
    for issue in result.get("issues", []):
        message = issue.get("message", "")
        matches = retrieve_knowledge(message, top_k=1)

        if matches:
            knowledge = matches[0]

            issue["knowledge"] = {
                "cwe_id": knowledge["id"],
                "title": knowledge["title"],
                "explanation": knowledge["description"],
                "impact": knowledge["impact"],
                "recommendation": knowledge["recommendation"],
                "reference": (
                    "https://cwe.mitre.org/data/definitions/"
                    + knowledge["id"].split("-")[1]
                    + ".html"
                ),
            }
        else:
            issue["knowledge"] = None

    return result
