import logging

from ai_engine.assistant.prompts import (
    ASSISTANT_SYSTEM_PROMPT,
    build_assistant_prompt
)
from ai_engine.assistant.knowledge import (
    retrieve_assistant_knowledge,
    build_knowledge_response
)
from ai_engine.assistant.history import (
    sanitize_history,
    append_message
)
from ai_engine.code_review.llm_provider import generate_response

logger = logging.getLogger(__name__)


def ask_assistant(
    question,
    code="",
    language="python",
    history=None,
    use_ai=False
):
    question = question.strip()
    history = sanitize_history(history)

    if not question:
        return {
            "status": "empty_question",
            "answer": "Please enter a question.",
            "source": "system",
            "history": history,
            "references": []
        }

    if len(question) > 4000 or len(code) > 20000:
        return {
            "status": "input_too_large",
            "answer": "Please shorten your input.",
            "source": "system",
            "history": history,
            "references": []
        }

    knowledge = retrieve_assistant_knowledge(question)
    answer = None
    source = "knowledge_base"

    if use_ai:
        try:
            prompt = build_assistant_prompt(
                question=question,
                code=code,
                language=language,
                history=history,
                knowledge=knowledge
            )

            response = generate_response(
                ASSISTANT_SYSTEM_PROMPT,
                prompt
            )

            if isinstance(response, str) and response.strip():
                answer = response.strip()[:20000]
                source = "generative_ai"

        except Exception as error:
            logger.warning(
                "Assistant provider failed: %s",
                type(error).__name__
            )

    if not answer:
        answer = build_knowledge_response(
            question, knowledge
        )

    history = append_message(
        history, "user", question
    )

    history = append_message(
        history, "assistant", answer
    )

    return {
        "status": "success",
        "answer": answer,
        "source": source,
        "history": history,
        "references": [
            {
                "cwe_id": item["id"],
                "title": item["title"]
            }
            for item in knowledge
        ]
    }
