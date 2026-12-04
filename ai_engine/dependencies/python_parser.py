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


def parse_pyproject(content):
    import tomllib

    try:
        manifest = tomllib.loads(content)
    except tomllib.TOMLDecodeError as exc:
        raise ValueError("Invalid pyproject.toml") from exc

    project = manifest.get("project", {})

    if not isinstance(project, dict):
        raise ValueError("Invalid pyproject project section")

    dependencies = []
    skipped = []

    def add_requirement(value, group):
        if not isinstance(value, str):
            skipped.append({
                "group": group,
                "reason": "Invalid dependency entry"
            })
            return

        try:
            requirement = Requirement(value)
        except InvalidRequirement:
            skipped.append({
                "requirement": value,
                "group": group,
                "reason": "Invalid or unsupported requirement"
            })
            return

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
            "group": group,
            "exact_version": version is not None
        })

    required = project.get("dependencies", [])

    if not isinstance(required, list):
        raise ValueError("Invalid project dependencies")

    for requirement in required:
        add_requirement(requirement, "main")

    optional = project.get("optional-dependencies", {})

    if not isinstance(optional, dict):
        raise ValueError("Invalid optional dependencies")

    for group, requirements in optional.items():
        if not isinstance(requirements, list):
            skipped.append({
                "group": group,
                "reason": "Invalid optional dependency group"
            })
            continue

        for requirement in requirements:
            add_requirement(requirement, group)

    return {
        "project": project.get("name"),
        "dependencies": dependencies,
        "skipped": skipped,
        "total_dependencies": len(dependencies),
        "exact_versions": sum(
            item["exact_version"] for item in dependencies
        )
    }
