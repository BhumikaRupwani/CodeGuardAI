import json

from ai_engine.dependencies.javascript_parser import EXACT_VERSION


def parse_package_lock(content):
    try:
        manifest = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid package-lock.json") from exc

    if not isinstance(manifest, dict):
        raise ValueError("Invalid lockfile structure")

    dependencies = []
    skipped = []
    seen = set()

    def add_package(name, details, path, direct=None):
        version = details.get("version")

        if not isinstance(version, str) or not EXACT_VERSION.fullmatch(version):
            skipped.append({
                "name": name,
                "reason": "Unresolved package version"
            })
            return

        key = (name, version)

        if key in seen:
            return

        seen.add(key)

        dependencies.append({
            "name": name,
            "ecosystem": "npm",
            "version": version,
            "exact_version": True,
            "path": path,
            "direct": direct,
            "development": bool(details.get("dev")),
            "optional": bool(details.get("optional"))
        })

    packages = manifest.get("packages")

    if isinstance(packages, dict):
        root = packages.get("", {})
        direct_names = set()

        for group in (
            "dependencies",
            "devDependencies",
            "optionalDependencies",
            "peerDependencies"
        ):
            direct_names.update(root.get(group, {}))

        for path, details in packages.items():
            if not path or not isinstance(details, dict):
                continue

            if details.get("link"):
                continue

            if "node_modules/" not in path:
                continue

            name = details.get("name") or path.rsplit(
                "node_modules/", 1
            )[-1]

            direct = (
                name in direct_names
                and path == f"node_modules/{name}"
            )

            add_package(name, details, path, direct)

    else:
        def walk(packages, prefix="", depth=0):
            if not isinstance(packages, dict):
                return

            for name, details in packages.items():
                if not isinstance(details, dict):
                    continue

                path = f"{prefix}node_modules/{name}"

                add_package(
                    name,
                    details,
                    path,
                    False if depth > 0 else None
                )

                walk(
                    details.get("dependencies", {}),
                    path + "/",
                    depth + 1
                )

        walk(manifest.get("dependencies", {}))

    return {
        "project": manifest.get("name"),
        "lockfile_version": manifest.get("lockfileVersion"),
        "dependencies": dependencies,
        "skipped": skipped,
        "total_dependencies": len(dependencies),
        "exact_versions": len(dependencies),
        "direct_dependencies": sum(
            item["direct"] is True for item in dependencies
        ),
        "transitive_dependencies": sum(
            item["direct"] is False for item in dependencies
        ),
        "unknown_relationships": sum(
            item["direct"] is None for item in dependencies
        )
    }
