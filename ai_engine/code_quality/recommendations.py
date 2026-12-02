def get_recommendation(message: str) -> str:
    message = message.lower()

    if "credential" in message:
        return (
            "Store sensitive credentials in environment variables "
            "instead of hardcoding them."
        )

    if "eval(" in message:
        return (
            "Avoid eval(). Use explicit parsing or ast.literal_eval() "
            "when parsing trusted, size-limited Python literals."
        )

    if "exec(" in message:
        return (
            "Avoid dynamic code execution. Use predefined functions "
            "and validate user inputs."
        )

    if "division by zero" in message:
        return "Check that the denominator is not zero before division."

    if "bare except" in message:
        return "Catch specific exception types instead of using bare except."

    if "syntax" in message:
        return "Check Python syntax, indentation and missing punctuation."

    return "Review the affected code and follow Python best practices."
