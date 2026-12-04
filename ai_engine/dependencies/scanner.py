from collections import Counter

from ai_engine.dependencies.python_parser import (
    parse_requirements,
    parse_pyproject,
)
from ai_engine.dependencies.javascript_parser import parse_package_json
from ai_engine.dependencies.lockfile_parser import (
    parse_package_lock,
    parse_poetry_lock,
    parse_pipfile_lock,
    parse_yarn_lock,
    parse_pnpm_lock,
)
from ai_engine.dependencies.osv_client import query_vulnerabilities
from ai_engine.dependencies.vulnerability import normalize_vulnerability
from ai_engine.dependencies.recommendations import generate_recommendation

MAX_SCAN_PACKAGES = 100

SEVERITY_ORDER = {
    "Critical": 5,
    "High": 4,
    "Medium": 3,
    "Low": 2,
    "Unknown": 1,
    "None": 0
}


def parse_manifest(content, filename):
    filename = filename.rsplit("/", 1)[-1]

    if filename.startswith("requirements") and filename.endswith(".txt"):
        return parse_requirements(content)

    if filename == "pyproject.toml":
        return parse_pyproject(content)

    if filename == "package.json":
        return parse_package_json(content)

    if filename == "package-lock.json":
        return parse_package_lock(content)

    if filename == "yarn.lock":
        return parse_yarn_lock(content)

    if filename == "pnpm-lock.yaml":
        return parse_pnpm_lock(content)

    if filename == "poetry.lock":
        return parse_poetry_lock(content)

    if filename == "Pipfile.lock":
        return parse_pipfile_lock(content)

    raise ValueError("Unsupported dependency manifest")


def scan_dependencies(content, filename, max_packages=50):
    max_packages = max(1, min(int(max_packages), MAX_SCAN_PACKAGES))

    parsed = parse_manifest(content, filename)
    dependencies = parsed["dependencies"]

    results = []
    errors = []
    severity_counts = Counter()
    vulnerable_packages = 0
    scanned_packages = 0
    unresolved_packages = 0
    skipped_limit = 0
    attempted_packages = 0
    cache = {}

    for dependency in dependencies:
        name = dependency["name"]
        version = dependency.get("version")
        ecosystem = dependency["ecosystem"]

        entry = {
            **dependency,
            "vulnerabilities": [],
            "vulnerability_count": 0
        }

        if not version:
            unresolved_packages += 1
            entry["status"] = "unresolved"
            results.append(entry)
            continue

        key = (ecosystem, name, version)

        if key not in cache:
            if attempted_packages >= max_packages:
                skipped_limit += 1
                entry["status"] = "scan_limit_reached"
                results.append(entry)
                continue

            attempted_packages += 1

            try:
                cache[key] = (
                    query_vulnerabilities(name, version, ecosystem),
                    None
                )
            except Exception as exc:
                cache[key] = ([], str(exc))

        vulnerabilities, error = cache[key]

        if error is not None:
            entry["status"] = "scan_failed"

            errors.append({
                "package": name,
                "version": version,
                "error": error
            })

            results.append(entry)
            continue

        for vulnerability in vulnerabilities:
            normalized = normalize_vulnerability(vulnerability)

            normalized["upgrade"] = generate_recommendation(
                vulnerability, name, version, ecosystem
            )

            entry["vulnerabilities"].append(normalized)
            severity_counts[normalized["severity"]] += 1

        entry["vulnerabilities"].sort(
            key=lambda item: SEVERITY_ORDER.get(item["severity"], 0),
            reverse=True
        )

        entry["vulnerability_count"] = len(entry["vulnerabilities"])
        scanned_packages += 1

        if entry["vulnerability_count"] > 0:
            vulnerable_packages += 1
            entry["status"] = "vulnerable"
        else:
            entry["status"] = "no_known_vulnerabilities"

        results.append(entry)

    total = len(dependencies)

    coverage = (
        round(scanned_packages / total * 100, 2)
        if total else 0
    )

    return {
        "filename": filename,
        "source": "OSV",
        "summary": {
            "total_dependencies": total,
            "scanned_packages": scanned_packages,
            "vulnerable_packages": vulnerable_packages,
            "unresolved_packages": unresolved_packages,
            "failed_packages": len(errors),
            "skipped_by_limit": skipped_limit,
            "total_vulnerabilities": sum(severity_counts.values()),
            "severity_counts": dict(severity_counts),
            "coverage_percent": coverage,
            "partial_scan": (
                scanned_packages < total
                or bool(parsed.get("skipped"))
            )
        },
        "dependencies": results,
        "errors": errors,
        "parser_warnings": parsed.get("skipped", [])
    }
