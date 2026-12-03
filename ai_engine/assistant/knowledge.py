import logging

from ai_engine.rag.hybrid_retriever import hybrid_search
from ai_engine.rag.retriever import retrieve_knowledge

logger = logging.getLogger(__name__)


def retrieve_assistant_knowledge(question, top_k=3):
    if not question.strip():
        return []

    try:
        results = hybrid_search(question, top_k=top_k)

        if results:
            return results

    except Exception as error:
        logger.warning(
            "Assistant semantic retrieval failed: %s",
            type(error).__name__
        )

    return retrieve_knowledge(question, top_k=top_k)


def build_knowledge_response(question, knowledge):
    if not knowledge:
        return (
            "I could not find relevant information in "
            "the security knowledge base. "
            "Try asking a more specific security question."
        )

    sections = [
        "Based on the CodeGuardAI security knowledge base:"
    ]

    for entry in knowledge:
        sections.append(
            f"\n{entry['title']} ({entry['id']})\n"
            f"Explanation: {entry['description']}\n"
            f"Impact: {entry['impact']}\n"
            f"Recommendation: {entry['recommendation']}"
        )

    return "\n".join(sections)
