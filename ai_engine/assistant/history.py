MAX_HISTORY_MESSAGES = 12
MAX_MESSAGE_LENGTH = 4000

VALID_ROLES = {"user", "assistant"}


def sanitize_history(history):
    if not isinstance(history, list):
        return []

    cleaned = []

    for message in history[-MAX_HISTORY_MESSAGES:]:
        if not isinstance(message, dict):
            continue

        role = message.get("role")
        content = message.get("content")

        if not isinstance(role, str):
            continue

        if role not in VALID_ROLES:
            continue

        if not isinstance(content, str):
            continue

        content = content.strip()

        if not content:
            continue

        cleaned.append({
            "role": role,
            "content": content[:MAX_MESSAGE_LENGTH]
        })

    return cleaned


def append_message(history, role, content):
    cleaned = sanitize_history(history)

    cleaned.append({
        "role": role,
        "content": content
    })

    return sanitize_history(cleaned)
