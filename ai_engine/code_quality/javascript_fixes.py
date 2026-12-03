def get_javascript_fix(message: str):
    message = message.lower()

    if "hardcoded credential" in message:
        return (
            "// Node.js server-side only\n"
            "const password = process.env.APP_PASSWORD;"
        )

    if "eval(" in message:
        return (
            "// When parsing JSON data\n"
            "const result = JSON.parse(userInput);"
        )

    if "cross-site scripting" in message:
        return "document.body.textContent = userInput;"

    if "strict equality" in message:
        return "if (value === expectedValue) {\n    // Handle match\n}"

    if "console" in message:
        return "// Remove unnecessary debug console statements."

    return None
