from packaging.requirements import Requirement, InvalidRequirement
from packaging.utils import canonicalize_name


def parse_requirements(content):
    dependencies = []
    skipped = []

    for number, raw_line in enumerate(
        content.splitlines(), start=1
    ):
        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        if line.startswith("-"):
            skipped.append({
                "line": number,
                "reason": "Unsupported requirement directive"
            })
            continue

        line = line.split(" #", 1)[0].strip()

        try:
            requirement = Requirement(line)

        except InvalidRequirement:
            skipped.append({
                "line": number,
                "reason": "Invalid or unsupported requirement"
            })
            continue

        version = None
        specifiers = list(requirement.specifier)

        if len(specifiers) == 1:
            specifier = specifiers[0]

            if (
                specifier.operator == "=="
                and "*" not in specifier.version
            ):
                version = specifier.version

        dependencies.append({
            "name": canonicalize_name(requirement.name),
            "ecosystem": "PyPI",
            "version": version,
            "constraint": str(requirement.specifier),
            "extras": sorted(requirement.extras),
            "marker": (
                str(requirement.marker)
                if requirement.marker else None
            ),
            "direct_url": bool(requirement.url),
            "line": number,
            "exact_version": version is not None
        })

    return {
        "dependencies": dependencies,
        "skipped": skipped,
        "total_dependencies": len(dependencies),
        "exact_versions": sum(
            item["exact_version"]
            for item in dependencies
        )
    }
