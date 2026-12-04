import ast


def scan_security(tree: ast.AST) -> list:
    issues = []

    def report(node, message, severity="high"):
        issues.append({
            "line": node.lineno,
            "type": "Security",
            "message": message,
            "severity": severity,
        })

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue

        name = ast.unparse(node.func)

        if name in {"os.system", "os.popen"}:
            report(node, "Potential command injection risk.")

        if name.startswith("subprocess."):
            for keyword in node.keywords:
                if (
                    keyword.arg == "shell"
                    and isinstance(keyword.value, ast.Constant)
                    and keyword.value.value is True
                ):
                    report(node, "Unsafe subprocess shell=True usage.")

        if name in {"hashlib.md5", "hashlib.sha1"}:
            report(node, "Weak cryptographic hash algorithm.", "medium")

        if name in {"pickle.load", "pickle.loads"}:
            report(node, "Potentially unsafe pickle deserialization.")

        if name in {"yaml.unsafe_load", "yaml.full_load"}:
            report(node, "Potentially unsafe YAML deserialization.")

        if name == "yaml.load":
            safe_loader = any(
                keyword.arg == "Loader"
                and ast.unparse(keyword.value) in {
                    "yaml.SafeLoader", "yaml.CSafeLoader"
                }
                for keyword in node.keywords
            )
            if not safe_loader:
                report(node, "YAML loading without an explicit safe loader.")

        if name == "tempfile.mktemp":
            report(node, "Insecure temporary file creation.")

        if name.endswith((".execute", ".executemany")) and node.args:
            query = node.args[0]

            if isinstance(query, ast.JoinedStr):
                report(node, "Potential SQL injection through formatted query.")

            elif isinstance(query, ast.BinOp) and isinstance(
                query.op, (ast.Add, ast.Mod)
            ):
                report(node, "Potential SQL injection through dynamic query.")

    return issues
