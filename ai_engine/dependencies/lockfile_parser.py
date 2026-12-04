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


def parse_poetry_lock(content):
    import tomllib

    from packaging.utils import canonicalize_name
    from packaging.version import InvalidVersion, Version

    try:
        manifest = tomllib.loads(content)
    except tomllib.TOMLDecodeError as exc:
        raise ValueError("Invalid poetry.lock") from exc

    packages = manifest.get("package", [])

    if not isinstance(packages, list):
        raise ValueError("Invalid Poetry lockfile structure")

    dependencies = []
    skipped = []
    seen = set()

    for index, package in enumerate(packages):
        if not isinstance(package, dict):
            skipped.append({
                "index": index,
                "reason": "Invalid package entry"
            })
            continue

        name = package.get("name")
        version = package.get("version")

        if not isinstance(name, str) or not name.strip():
            skipped.append({
                "index": index,
                "reason": "Missing package name"
            })
            continue

        if not isinstance(version, str):
            skipped.append({
                "name": name,
                "reason": "Missing exact package version"
            })
            continue

        try:
            Version(version)
        except InvalidVersion:
            skipped.append({
                "name": name,
                "reason": "Invalid package version"
            })
            continue

        normalized_name = canonicalize_name(name)
        key = (normalized_name, version)

        if key in seen:
            continue

        seen.add(key)

        dependencies.append({
            "name": normalized_name,
            "ecosystem": "PyPI",
            "version": version,
            "exact_version": True,
            "category": package.get("category"),
            "groups": package.get("groups", []),
            "optional": bool(package.get("optional", False))
        })

    return {
        "project": None,
        "dependencies": dependencies,
        "skipped": skipped,
        "total_dependencies": len(dependencies),
        "exact_versions": len(dependencies)
    }


def parse_pipfile_lock(content):
    import json
    import re

    from packaging.utils import canonicalize_name
    from packaging.version import InvalidVersion, Version

    try:
        manifest = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid Pipfile.lock") from exc

    if not isinstance(manifest, dict):
        raise ValueError("Invalid Pipfile.lock structure")

    dependencies = []
    skipped = []
    seen = set()

    for group in ("default", "develop"):
        packages = manifest.get(group, {})

        if not isinstance(packages, dict):
            raise ValueError("Invalid Pipfile.lock dependency group")

        for name, details in packages.items():
            if not isinstance(details, dict):
                skipped.append({
                    "name": name,
                    "reason": "Invalid package entry"
                })
                continue

            version_spec = details.get("version")

            if not isinstance(version_spec, str):
                skipped.append({
                    "name": name,
                    "reason": "Missing exact package version"
                })
                continue

            match = re.fullmatch(r"==\s*(.+)", version_spec)

            if not match:
                skipped.append({
                    "name": name,
                    "reason": "Package version is not exact"
                })
                continue

            version = match.group(1).strip()

            try:
                Version(version)
            except InvalidVersion:
                skipped.append({
                    "name": name,
                    "reason": "Invalid package version"
                })
                continue

            normalized_name = canonicalize_name(name)
            key = (normalized_name, version)

            if key in seen:
                continue

            seen.add(key)

            dependencies.append({
                "name": normalized_name,
                "ecosystem": "PyPI",
                "version": version,
                "exact_version": True,
                "group": group,
                "markers": details.get("markers"),
                "extras": details.get("extras", [])
            })

    return {
        "project": None,
        "dependencies": dependencies,
        "skipped": skipped,
        "total_dependencies": len(dependencies),
        "exact_versions": len(dependencies)
    }


def parse_yarn_lock(content):
    import re

    from packaging.version import InvalidVersion, Version

    dependencies = []
    skipped = []
    seen = set()

    entries = re.split(r"\n(?=\S)", content.strip())

    for entry in entries:
        lines = entry.splitlines()

        if not lines or lines[0].startswith("#"):
            continue

        header = lines[0].strip()

        if header.startswith("__metadata:"):
            continue

        version_match = re.search(
            r'^\s+version\s+"([^"]+)"\s*$',
            entry,
            re.MULTILINE
        )

        if not version_match:
            skipped.append({
                "selector": header,
                "reason": "Missing exact package version"
            })
            continue

        version = version_match.group(1)

        try:
            Version(version)
        except InvalidVersion:
            skipped.append({
                "selector": header,
                "reason": "Invalid package version"
            })
            continue

        selectors = re.findall(
            r'"([^"]+)"|([^,\s]+)',
            header.rstrip(":")
        )

        for quoted, unquoted in selectors:
            selector = quoted or unquoted

            if not selector:
                continue

            match = re.match(
                r'^(@[^/]+/[^@]+|[^@]+)@(.+)$',
                selector
            )

            if not match:
                continue

            name = match.group(1).lower()
            key = (name, version)

            if key in seen:
                continue

            seen.add(key)

            dependencies.append({
                "name": name,
                "ecosystem": "npm",
                "version": version,
                "exact_version": True,
                "selector": selector
            })

    return {
        "project": None,
        "dependencies": dependencies,
        "skipped": skipped,
        "total_dependencies": len(dependencies),
        "exact_versions": len(dependencies)
    }
