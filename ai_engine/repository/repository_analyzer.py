from ai_engine.repository.security_score import calculate_security_score
from collections import Counter

from ai_engine.repository.file_discovery import (
    discover_repository_files
)
from ai_engine.repository.source_loader import (
    load_repository_sources
)
from ai_engine.code_quality.analyzer import (
    analyze_python_code
)
from ai_engine.code_quality.javascript_analyzer import (
    analyze_javascript_code
)


def analyze_source_file(item):
    language = item["language"]
    code = item["code"]

    if language == "python":
        result = analyze_python_code(code)

    elif language == "javascript":
        result = analyze_javascript_code(code)

    else:
        raise ValueError("Unsupported language.")

    issues = result.get("issues", [])

    return {
        "path": item["path"],
        "language": language,
        "size": item["size"],
        "lines": len(code.splitlines()),
        "issue_count": len(issues),
        "issues": issues
    }


def analyze_repository(url, max_files=10):
    max_files = max(1, min(max_files, 50))

    discovery = discover_repository_files(url)

    loaded = load_repository_sources(
        discovery,
        max_files=max_files
    )

    reports = []
    errors = list(loaded["errors"])

    severity_counts = Counter()
    language_counts = Counter()

    for item in loaded["sources"]:
        try:
            report = analyze_source_file(item)

            reports.append(report)
            language_counts[report["language"]] += 1

            for issue in report["issues"]:
                severity = str(
                    issue.get("severity", "unknown")
                ).lower()

                severity_counts[severity] += 1

        except Exception as error:
            errors.append({
                "path": item["path"],
                "error": str(error)
            })

    result = {
        "repository": discovery["repository"],
        "summary": {
            "supported_files": discovery["total_supported_files"],
            "analyzed_files": len(reports),
            "failed_files": len(errors),
            "total_lines": sum(
                item["lines"] for item in reports
            ),
            "total_issues": sum(
                item["issue_count"] for item in reports
            ),
            "affected_files": sum(
                item["issue_count"] > 0
                for item in reports
            ),
            "severity_counts": dict(severity_counts),
            "language_counts": dict(language_counts),
            "partial_analysis": (
                discovery["truncated"]
                or len(reports) < discovery["total_supported_files"]
                or bool(errors)
            )
        },
        "files": reports,
        "errors": errors
    }

    result["security"] = calculate_security_score(result["summary"])
    return result
