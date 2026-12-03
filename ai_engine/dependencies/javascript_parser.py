import json
import re

EXACT_VERSION = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z.-]+)?"
    r"(?:\+[0-9A-Za-z.-]+)?$"
)

DEPENDENCY_GROUPS = {
    "dependencies": "production",
    "devDependencies": "development",
    "optionalDependencies": "optional",
    "peerDependencies": "peer"
}


def parse_package_json(content):
    try:
        manifest = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid package.json") from exc

    if not isinstance(manifest, dict):
        raise ValueError("Invalid package.json structure")

    dependencies = []
    skipped = []

    for group, dependency_type in DEPENDENCY_GROUPS.items():
        packages = manifest.get(group, {})

        if not isinstance(packages, dict):
            skipped.append({
                "group": group,
                "reason": "Invalid dependency group"
            })
            continue

        for name, constraint in packages.items():
            if not isinstance(constraint, str):
                skipped.append({
                    "name": name,
                    "reason": "Invalid version constraint"
                })
                continue

            constraint = constraint.strip()

            version = (
                constraint
                if EXACT_VERSION.fullmatch(constraint)
                else None
            )

            dependencies.append({
                "name": name,
                "ecosystem": "npm",
                "version": version,
                "constraint": constraint,
                "dependency_type": dependency_type,
                "exact_version": version is not None
            })

    return {
        "project": manifest.get("name"),
        "dependencies": dependencies,
        "skipped": skipped,
        "total_dependencies": len(dependencies),
        "exact_versions": sum(
            item["exact_version"]
            for item in dependencies
        )
    }
