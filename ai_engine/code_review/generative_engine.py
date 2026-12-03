import logging

from ai_engine.code_review.llm_config import get_llm_config
from ai_engine.code_review.llm_provider import generate_response
from ai_engine.code_review.prompt_engine import (
    SYSTEM_PROMPT,
    build_review_prompt
)
from ai_engine.code_review.response_validator import (
    validate_ai_response
)

logger = logging.getLogger(__name__)


def generate_ai_review(code, language, analysis):
    config = get_llm_config()

    fallback = {
        "status": "unavailable",
        "source": "static_analysis",
        "review": None
    }

    if not config.enabled:
        return {**fallback, "status": "disabled"}

    if not code.strip():
        return {**fallback, "status": "empty_input"}

    if len(code) > 20000:
        return {**fallback, "status": "input_too_large"}

    try:
        prompt = build_review_prompt(
            code, language, analysis
        )

        response = generate_response(
            SYSTEM_PROMPT,
            prompt
        )

        validated = validate_ai_response(response)

        if validated is None:
            return fallback

        return {
            "status": "success",
            "source": "generative_ai",
            "review": validated
        }

    except Exception as error:
        logger.warning(
            "AI review failed: %s",
            type(error).__name__
        )
        return fallback
