from packaging.utils import canonicalize_name


def normalize_name(name, ecosystem):
    if ecosystem == "PyPI":
        return canonicalize_name(name)

    return name


def extract_fixed_versions(vulnerability, name, ecosystem):
    fixed_versions = set()

    for affected in vulnerability.get("affected", []):
        package = affected.get("package", {})

        if package.get("ecosystem") != ecosystem:
            continue

        affected_name = package.get("name", "")

        if normalize_name(
            affected_name, ecosystem
        ) != normalize_name(name, ecosystem):
            continue

        for version_range in affected.get("ranges", []):
            if version_range.get("type") not in {
                "ECOSYSTEM", "SEMVER"
            }:
                continue

            for event in version_range.get("events", []):
                fixed = event.get("fixed")

                if isinstance(fixed, str) and fixed:
                    fixed_versions.add(fixed)

    return sorted(fixed_versions)


def generate_recommendation(
    vulnerability, name, version, ecosystem
):
    fixed_versions = extract_fixed_versions(
        vulnerability, name, ecosystem
    )

    if not fixed_versions:
        return {
            "package": name,
            "current_version": version,
            "fixed_versions": [],
            "status": "manual_review_required",
            "recommendation": (
                "No patched version is listed in this advisory. "
                "Review the advisory and consider alternatives "
                "or available mitigation measures."
            )
        }

    return {
        "package": name,
        "current_version": version,
        "fixed_versions": fixed_versions,
        "status": "patch_available",
        "recommendation": (
            "Review the advisory-listed patched versions: "
            + ", ".join(fixed_versions)
            + ". Select a compatible version and rescan "
            "before deployment."
        )
    }
