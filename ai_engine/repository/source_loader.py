import base64
import re

from ai_engine.repository.github_client import github_request
from ai_engine.repository.file_discovery import MAX_FILE_SIZE


def load_source_code(repository, sha):
    if not re.fullmatch(
        r"[A-Za-z0-9-]{1,39}/[A-Za-z0-9_.-]{1,100}",
        repository
    ):
        raise ValueError("Invalid repository name.")

    if repository.split("/")[-1] in {".", ".."}:
        raise ValueError("Invalid repository name.")

    if not re.fullmatch(r"[a-fA-F0-9]{40}", sha):
        raise ValueError("Invalid file SHA.")

    data = github_request(
        f"/repos/{repository}/git/blobs/{sha}"
    )

    if data.get("size", 0) > MAX_FILE_SIZE:
        raise ValueError("Source file exceeds size limit.")

    if data.get("encoding") != "base64":
        raise ValueError("Unsupported file encoding.")

    content = base64.b64decode(data["content"])

    if len(content) > MAX_FILE_SIZE:
        raise ValueError("Decoded file exceeds size limit.")

    return content.decode("utf-8-sig")


def load_repository_sources(discovery, max_files=10):
    repository = discovery["repository"]["full_name"]

    sources = []
    errors = []

    for item in discovery["selected_files"][:max_files]:
        try:
            code = load_source_code(
                repository,
                item["sha"]
            )

            sources.append({
                **item,
                "code": code
            })

        except Exception as error:
            errors.append({
                "path": item["path"],
                "error": str(error)
            })

    return {
        "repository": discovery["repository"],
        "sources": sources,
        "errors": errors,
        "loaded_files": len(sources),
        "failed_files": len(errors)
    }
