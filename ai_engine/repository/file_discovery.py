from urllib.parse import quote

from ai_engine.repository.github_client import (
    github_request,
    get_repository_metadata
)

SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript"
}

EXCLUDED_DIRECTORIES = {
    "node_modules",
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    "vendor",
    "coverage"
}

MAX_FILE_SIZE = 100000
MAX_FILES = 50


def detect_language(path):
    for extension, language in SUPPORTED_EXTENSIONS.items():
        if path.lower().endswith(extension):
            return language

    return None




def file_priority(item):
    path = item["path"].lower()
    parts = path.split("/")
    filename = parts[-1]
    stem = filename.rsplit(".", 1)[0]

    priority = 100

    # Prioritize core application directories
    core_directories = {
        "src", "app", "backend", "server",
        "api", "core", "lib", "services",
        "routes", "controllers", "middleware"
    }

    if any(part in core_directories for part in parts[:-1]):
        priority -= 35

    # Prioritize security-sensitive files
    security_keywords = {
        "auth", "security", "login", "password",
        "database", "config", "session",
        "middleware", "permission", "token",
        "credential", "secret", "oauth",
        "jwt", "crypto", "access", "user"
    }

    if any(keyword in stem for keyword in security_keywords):
        priority -= 40

    # Prioritize application entry points
    important_files = {
        "main", "app", "index", "server",
        "routes", "router", "settings",
        "config", "database", "models"
    }

    if stem in important_files:
        priority -= 20

    # Deprioritize test and documentation files
    low_priority_directories = {
        "tests", "test", "docs", "examples",
        "demo", "samples", "benchmarks"
    }

    if any(part in low_priority_directories for part in parts[:-1]):
        priority += 100

    if filename.startswith("test_") or filename.endswith("_test.py"):
        priority += 60

    return priority, path



def discover_repository_files(url):
    metadata = get_repository_metadata(url)

    repository = metadata["full_name"]
    branch = quote(metadata["default_branch"], safe="")

    data = github_request(
        f"/repos/{repository}/git/trees/{branch}?recursive=1"
    )

    files = []

    for item in data.get("tree", []):
        if item.get("type") != "blob":
            continue

        path = item["path"]

        if any(
            part in EXCLUDED_DIRECTORIES
            for part in path.split("/")
        ):
            continue

        language = detect_language(path)

        if not language:
            continue

        if path.endswith(".min.js"):
            continue

        size = item.get("size", 0)

        if size > MAX_FILE_SIZE:
            continue

        files.append({
            "path": path,
            "language": language,
            "size": size,
            "sha": item["sha"]
        })

    files.sort(key=file_priority)

    return {
        "repository": metadata,
        "total_supported_files": len(files),
        "selected_files": files[:MAX_FILES],
        "truncated": (
            len(files) > MAX_FILES
            or data.get("truncated", False)
        )
    }
