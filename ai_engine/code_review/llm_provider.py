import json
import logging
from urllib.request import Request, urlopen
from urllib.parse import urlparse

from ai_engine.code_review.llm_config import get_llm_config

logger = logging.getLogger(__name__)


def generate_response(system_prompt, user_prompt):
    config = get_llm_config()

    if not config.enabled:
        return None

    if not config.model or not config.base_url:
        return None

    if config.provider != "openai-compatible":
        return None

    url = config.base_url.rstrip("/") + "/chat/completions"
    parsed = urlparse(url)

    if parsed.scheme != "https":
        if not (
            parsed.scheme == "http"
            and parsed.hostname in ("localhost", "127.0.0.1")
        ):
            return None

    payload = {
        "model": config.model,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "temperature": 0.2,
        "max_tokens": 1500
    }

    headers = {
        "Content-Type": "application/json"
    }

    if config.api_key:
        headers["Authorization"] = f"Bearer {config.api_key}"

    try:
        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST"
        )

        with urlopen(request, timeout=config.timeout) as response:
            result = json.loads(response.read())

        return result["choices"][0]["message"]["content"]

    except Exception as error:
        logger.warning(
            "LLM request failed: %s",
            type(error).__name__
        )
        return None
