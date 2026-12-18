
import ast


def resolve_name(node, aliases):
    if isinstance(node, ast.Name):
        return aliases.get(node.id, node.id)

    if isinstance(node, ast.Attribute):
        return f"{resolve_name(node.value, aliases)}.{node.attr}"

    return ast.unparse(node)


def scan_security(tree: ast.AST) -> list:
    issues = []
    aliases = {}

    def report(node, message, severity="high"):
        issues.append({
            "line": node.lineno,
            "type": "Security",
            "message": message,
            "severity": severity,
        })

    # Resolve imported modules and functions.
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for item in node.names:
                if item.asname:
                    aliases[item.asname] = item.name

        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            for item in node.names:
                if item.name != "*":
                    aliases[item.asname or item.name] = (
                        f"{node.module}.{item.name}"
                    )

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue

        name = resolve_name(node.func, aliases)

        # Command injection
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

        # Weak cryptography
        if name in {"hashlib.md5", "hashlib.sha1"}:
            report(node, "Weak cryptographic hash algorithm.", "medium")

        # Unsafe deserialization
        if name in {
            "pickle.load", "pickle.loads",
            "_pickle.load", "_pickle.loads",
            "dill.load", "dill.loads",
            "marshal.load", "marshal.loads",
        }:
            report(node, f"Potentially unsafe {name.split('.')[0]} deserialization.")

        if name in {"yaml.unsafe_load", "yaml.full_load"}:
            report(node, "Potentially unsafe YAML deserialization.")

        if name == "yaml.load":
            loaders = [
                keyword.value
                for keyword in node.keywords
                if keyword.arg == "Loader"
            ]

            if len(node.args) > 1:
                loaders.append(node.args[1])

            safe_loader = any(
                resolve_name(loader, aliases) in {
                    "yaml.SafeLoader", "yaml.CSafeLoader"
                }
                for loader in loaders
            )

            if not safe_loader:
                report(node, "YAML loading without an explicit safe loader.")

        # Insecure temporary files
        if name == "tempfile.mktemp":
            report(node, "Insecure temporary file creation.")

        # SQL injection
        if name.endswith((".execute", ".executemany")) and node.args:
            query = node.args[0]

            if isinstance(query, ast.JoinedStr):
                report(node, "Potential SQL injection through formatted query.")

            elif isinstance(query, ast.BinOp) and isinstance(
                query.op, (ast.Add, ast.Mod)
            ):
                report(node, "Potential SQL injection through dynamic query.")

            elif (
                isinstance(query, ast.Call)
                and isinstance(query.func, ast.Attribute)
                and query.func.attr == "format"
            ):
                report(node, "Potential SQL injection through string formatting.")

        # Insecure TLS verification
        if name.startswith(("requests.", "httpx.")):
            for keyword in node.keywords:
                if (
                    keyword.arg == "verify"
                    and isinstance(keyword.value, ast.Constant)
                    and keyword.value.value is False
                ):
                    report(node, "TLS certificate verification disabled.")

        if name == "ssl._create_unverified_context":
            report(node, "Insecure SSL context disables certificate verification.")

        # Insecure random generators for security-sensitive values
        if name in {
            "random.random",
            "random.randint",
            "random.randrange",
            "random.choice",
            "random.choices",
            "random.getrandbits",
        }:
            report(
                node,
                "Non-cryptographic random generator. Avoid for security-sensitive values.",
                "low",
            )

        # Unsafe XML parsing
        if name in {
            "xml.dom.minidom.parse",
            "xml.dom.minidom.parseString",
        }:
            report(
                node,
                "Potentially unsafe XML parsing of untrusted input.",
                "medium",
            )

    return issues
