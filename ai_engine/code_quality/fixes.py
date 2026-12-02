def get_suggested_fix(message: str) -> str | None:
    message = message.lower()

    if "hardcoded credential" in message:
        return 'import os\n\npassword = os.environ["APP_PASSWORD"]'

    if "eval(" in message:
        return (
            "# Example: parse JSON instead of executing code\n"
            "import json\n\n"
            "result = json.loads(user_input)"
        )

    if "exec(" in message:
        return (
            'def allowed_action():\n    print("Action completed")\n\nallowed_action()'
        )

    if "division by zero" in message:
        return (
            "if denominator != 0:\n"
            "    result = numerator / denominator\n"
            "else:\n"
            '    raise ValueError("Denominator cannot be zero")'
        )

    if "bare except" in message:
        return (
            "try:\n"
            "    result = int(user_input)\n"
            "except ValueError as error:\n"
            "    print(error)"
        )

    return None
