import ast

from ai_engine.security.scanner import scan_security


def analyze_python_code(code: str) -> dict:
    issues = []

    def add_issue(line, category, message, severity):
        issues.append(
            {
                "line": line,
                "type": category,
                "message": message,
                "severity": severity,
            }
        )

    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        add_issue(
            error.lineno,
            "Syntax Error",
            error.msg,
            "high",
        )
        return {
            "status": "error",
            "total_issues": len(issues),
            "issues": issues,
        }

    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id in {"eval", "exec"}
        ):
            add_issue(
                node.lineno,
                "Security",
                f"Avoid unsafe {node.func.id}() usage.",
                "high",
            )

        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and (
                    target.id.lower() in {"password", "secret", "api_key", "token"}
                    and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)
                    and node.value.value
                ):
                    add_issue(
                        node.lineno,
                        "Security",
                        "Potential hardcoded credential.",
                        "high",
                    )

        if isinstance(node, ast.ExceptHandler) and node.type is None:
            add_issue(
                node.lineno,
                "Code Quality",
                "Avoid bare except statements.",
                "medium",
            )

        if (
            isinstance(node, ast.BinOp)
            and isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod))
            and isinstance(node.right, ast.Constant)
            and isinstance(node.right.value, (int, float))
            and node.right.value == 0
        ):
            add_issue(
                node.lineno,
                "Bug",
                "Possible division by zero.",
                "high",
            )

    issues.extend(scan_security(tree))

    issues.sort(key=lambda issue: issue["line"] or 0)

    return {
        "status": "success",
        "total_issues": len(issues),
        "issues": issues,
    }
