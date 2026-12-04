import base64
from urllib.parse import quote
from collections import Counter

from ai_engine.repository.github_client import (
    github_request,
    get_repository_metadata
)

from ai_engine.dependencies.discovery import (
    discover_dependency_files,
    MAX_MANIFEST_SIZE
)

from ai_engine.dependencies.scanner import scan_dependencies

SUPPORTED_FILES = {
    "requirements.txt",
    "requirements-dev.txt",
    "requirements-ai.txt",
    "pyproject.toml",
    "poetry.lock",
    "Pipfile.lock",
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock"
}


def scan_repository_dependencies(
    url, max_manifests=3, max_packages=20
):
    max_manifests = max(1, min(int(max_manifests), 5))
    max_packages = max(1, min(int(max_packages), 20))

    repository = get_repository_metadata(url)
    full_name = repository["full_name"]
    branch = quote(repository["default_branch"], safe="")

    tree = github_request(
        f"/repos/{full_name}/git/trees/{branch}?recursive=1"
    )

    discovered = discover_dependency_files(
        tree.get("tree", [])
    )

    supported = [
        item for item in discovered
        if item["path"].rsplit("/", 1)[-1] in SUPPORTED_FILES
    ]

    supported.sort(key=lambda item: (
        not item["path"].endswith("package-lock.json"),
        item["path"]
    ))

    reports = []
    errors = []
    totals = Counter()
    severity_counts = Counter()

    for item in supported[:max_manifests]:
        path = item["path"]

        try:
            blob = github_request(
                f"/repos/{full_name}/git/blobs/{item['sha']}"
            )

            if blob.get("encoding") != "base64":
                raise ValueError("Unsupported file encoding")

            raw = base64.b64decode(blob["content"])

            if len(raw) > MAX_MANIFEST_SIZE:
                raise ValueError("Manifest exceeds size limit")

            content = raw.decode("utf-8-sig")

            report = scan_dependencies(
                content,
                path,
                max_packages=max_packages
            )

            reports.append(report)

            for key in (
                "total_dependencies",
                "scanned_packages",
                "vulnerable_packages",
                "unresolved_packages",
                "failed_packages",
                "skipped_by_limit",
                "total_vulnerabilities"
            ):
                totals[key] += report["summary"][key]

            severity_counts.update(
                report["summary"]["severity_counts"]
            )

        except Exception as exc:
            errors.append({
                "path": path,
                "error": str(exc)
            })

    total = totals["total_dependencies"]

    coverage = (
        round(totals["scanned_packages"] / total * 100, 2)
        if total else 0
    )

    return {
        "repository": repository,
        "source": "OSV",
        "summary": {
            "discovered_manifests": len(discovered),
            "supported_manifests": len(supported),
            "scanned_manifests": len(reports),
            "failed_manifests": len(errors),
            **{
                key: totals[key]
                for key in (
                    "total_dependencies",
                    "scanned_packages",
                    "vulnerable_packages",
                    "unresolved_packages",
                    "failed_packages",
                    "skipped_by_limit",
                    "total_vulnerabilities"
                )
            },
            "severity_counts": dict(severity_counts),
            "coverage_percent": coverage,
            "partial_scan": (
                len(supported) > max_manifests
                or len(reports) < min(len(supported), max_manifests)
                or bool(tree.get("truncated"))
                or bool(errors)
                or any(
                    report["summary"]["partial_scan"]
                    for report in reports
                )
            )
        },
        "manifests": reports,
        "errors": errors
    }
