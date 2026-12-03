import re
from urllib.parse import urlparse


def parse_github_url(url):
    if not isinstance(url, str):
        return None

    try:
        parsed = urlparse(url.strip())

        if parsed.scheme != "https":
            return None

        if parsed.netloc.lower() != "github.com":
            return None

        if parsed.query or parsed.fragment:
            return None

        parts = parsed.path.strip("/").split("/")

        if len(parts) != 2:
            return None

        owner, repository = parts

        if repository.endswith(".git"):
            repository = repository[:-4]

        if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", owner):
            return None

        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", repository):
            return None

        if repository in {".", ".."}:
            return None

        return {
            "owner": owner,
            "repository": repository,
            "full_name": f"{owner}/{repository}",
            "url": f"https://github.com/{owner}/{repository}"
        }

    except ValueError:
        return None
