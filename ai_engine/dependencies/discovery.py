from pathlib import PurePosixPath

DEPENDENCY_FILES = {
    "requirements.txt": "PyPI",
    "requirements-dev.txt": "PyPI",
    "requirements-ai.txt": "PyPI",
    "pyproject.toml": "PyPI",
    "Pipfile": "PyPI",
    "Pipfile.lock": "PyPI",
    "poetry.lock": "PyPI",
    "package.json": "npm",
    "package-lock.json": "npm",
    "yarn.lock": "npm",
    "pnpm-lock.yaml": "npm"
}

EXCLUDED_DIRECTORIES = {
    "node_modules",
    ".git",
    ".venv",
    "venv",
    "dist",
    "build",
    "vendor"
}

MAX_MANIFEST_SIZE = 2000000


def detect_dependency_file(path):
    parts = PurePosixPath(path).parts

    if any(part in EXCLUDED_DIRECTORIES for part in parts[:-1]):
        return None

    filename = PurePosixPath(path).name

    return DEPENDENCY_FILES.get(filename)


def discover_dependency_files(tree):
    files = []

    for item in tree:
        if item.get("type") != "blob":
            continue

        path = item["path"]
        ecosystem = detect_dependency_file(path)

        if not ecosystem:
            continue

        if item.get("size", 0) > MAX_MANIFEST_SIZE:
            continue

        files.append({
            "path": path,
            "ecosystem": ecosystem,
            "size": item.get("size", 0),
            "sha": item["sha"]
        })

    return sorted(files, key=lambda item: item["path"])
