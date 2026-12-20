import re


def analyze_javascript_code(code: str) -> dict:
    issues = []

    rules = [
        (r"\beval\s*\(", "Security",
         "Avoid unsafe eval() usage.", "high"),

        (r"\bnew\s+Function\s*\(", "Security",
         "Avoid dynamic Function constructor.", "high"),

        (r"\.innerHTML\s*=", "Security",
         "Potential cross-site scripting risk.", "high"),

        (r"\bdocument\.write\s*\(", "Security",
         "Avoid unsafe document.write() usage.", "high"),

        (r"\bvar\s+\w+", "Code Quality",
         "Prefer let or const instead of var.", "low"),

        (r"\bconsole\.log\s*\(", "Code Quality",
         "Review debug console statements.", "low"),

        (r"(?<![=!])==(?!=)", "Code Quality",
         "Prefer strict equality (===).", "medium"),

        (r"\b(?:password|secret|api_key|apiKey|token)"
         r"\s*=\s*['\"][^'\"]+['\"]",
         "Security", "Potential hardcoded credential.", "high"),

        (r"\bdebugger\s*;", "Code Quality",
         "Remove debugger statements.", "medium"),
                 (r"\.outerHTML\s*=(?!=)", "Security",
         "Potential cross-site scripting risk.", "high"),

        (r"\.insertAdjacentHTML\s*\(", "Security",
         "Potential cross-site scripting through HTML insertion.", "high"),

        (r"\bchild_process\.(?:exec|execSync)\s*\(", "Security",
         "Potential command injection risk.", "high"),

        (r"\bcrypto\.createHash\s*\(\s*['\"](?:md5|sha1)['\"]",
         "Security", "Weak cryptographic hash algorithm.", "medium"),

        (r"\brejectUnauthorized\s*:\s*false\b", "Security",
         "TLS certificate verification disabled.", "high"),

        (r"\bdocument\.writeln\s*\(", "Security",
         "Potential cross-site scripting risk.", "high"),
    ]

    for line_number, line in enumerate(code.splitlines(), 1):
        if line.strip().startswith("//"):
            continue

        for pattern, category, message, severity in rules:
            if re.search(pattern, line):
                issues.append({
                    "line": line_number,
                    "type": category,
                    "message": message,
                    "severity": severity,
                })

    return {
        "status": "success",
        "total_issues": len(issues),
        "issues": issues,
    }
