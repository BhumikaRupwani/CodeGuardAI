from ai_engine.dependencies.scanner import parse_manifest
from ai_engine.dependencies.license_client import fetch_license_metadata
from ai_engine.dependencies.license_analyzer import analyze_licenses


def scan_dependency_licenses(content, filename, max_packages=50):
    max_packages = max(1, min(int(max_packages), 100))

    parsed = parse_manifest(content, filename)
    dependencies = parsed["dependencies"]

    packages = []
    errors = []
    cache = {}
    attempted = 0
    skipped_by_limit = 0

    for dependency in dependencies:
        name = dependency["name"]
        version = dependency.get("version")
        ecosystem = dependency["ecosystem"]

        package = {
            "package": name,
            "version": version,
            "license": None
        }

        if not version:
            package["metadata_status"] = "unresolved"
            packages.append(package)
            continue

        key = (ecosystem, name, version)

        if key not in cache:
            if attempted >= max_packages:
                skipped_by_limit += 1
                package["metadata_status"] = "scan_limit_reached"
                packages.append(package)
                continue

            attempted += 1

            try:
                cache[key] = fetch_license_metadata(
                    name, version, ecosystem
                )
            except Exception as exc:
                cache[key] = {
                    "license": None,
                    "status": "failed",
                    "error": str(exc)
                }

        metadata = cache[key]

        package["license"] = metadata.get("license")
        package["metadata_status"] = metadata.get(
            "status", "unknown"
        )

        if metadata.get("error"):
            errors.append({
                "package": name,
                "version": version,
                "error": metadata["error"]
            })

        packages.append(package)

    analysis = analyze_licenses(packages)

    analysis["summary"].update({
        "scanned_packages": attempted,
        "failed_metadata_requests": len(errors),
        "skipped_by_limit": skipped_by_limit,
        "partial_scan": (
            bool(errors)
            or skipped_by_limit > 0
            or bool(parsed.get("skipped"))
            or len(packages) < len(dependencies)
        )
    })

    analysis["filename"] = filename
    analysis["source"] = "PyPI and npm registries"
    analysis["metadata_errors"] = errors
    analysis["parser_warnings"] = parsed.get("skipped", [])

    return analysis
