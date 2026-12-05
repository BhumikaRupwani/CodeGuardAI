
import json
import os
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from ai_engine.repository.github_parser import parse_github_url

API_BASE = "https://api.github.com"


def github_request(endpoint):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "CodeGuardAI",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    github_token = os.getenv("GITHUB_TOKEN", "").strip()

    if github_token:
        headers["Authorization"] = f"Bearer {github_token}"

    request = Request(API_BASE + endpoint, headers=headers)

    try:
        with urlopen(request, timeout=20) as response:
            return json.loads(response.read(10_000_000))

    except HTTPError as error:
        if error.code == 401:
            raise RuntimeError(
                "GitHub rejected GITHUB_TOKEN. Check token validity and expiry."
            )

        if error.code == 404:
            raise RuntimeError("Repository not found or private.")

        if error.code in (403, 429):
            raise RuntimeError(
                "GitHub API rate limit or access restriction. "
                "Check GITHUB_TOKEN and try again after the limit resets."
            )

        raise RuntimeError(f"GitHub API error: {error.code}")

    except URLError:
        raise RuntimeError("Unable to connect to GitHub.")


def get_repository_metadata(url):
    repository = parse_github_url(url)

    if not repository:
        raise ValueError("Invalid GitHub repository URL.")

    data = github_request(
        f"/repos/{repository['full_name']}"
    )

    return {
        "name": data["name"],
        "full_name": data["full_name"],
        "description": data.get("description"),
        "url": data["html_url"],
        "language": data.get("language"),
        "default_branch": data["default_branch"],
        "stars": data.get("stargazers_count", 0),
        "forks": data.get("forks_count", 0),
        "open_issues": data.get("open_issues_count", 0),
        "size_kb": data.get("size", 0),
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
        "private": data.get("private", False)
    }
