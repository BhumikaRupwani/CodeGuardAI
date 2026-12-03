import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

OSV_API = "https://api.osv.dev/v1/query"
SUPPORTED_ECOSYSTEMS = {"PyPI", "npm"}
REQUEST_TIMEOUT = 20


def query_vulnerabilities(name, version, ecosystem):
    if ecosystem not in SUPPORTED_ECOSYSTEMS:
        raise ValueError("Unsupported package ecosystem")

    if not name or not version:
        raise ValueError("Package name and exact version required")

    payload = {
        "package": {
            "name": name,
            "ecosystem": ecosystem
        },
        "version": version
    }

    request = Request(
        OSV_API,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "CodeGuardAI"
        },
        method="POST"
    )

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            raw = response.read(10000001)

            if len(raw) > 10000000:
                raise RuntimeError("OSV response too large")

            result = json.loads(raw)

    except HTTPError as exc:
        raise RuntimeError(
            f"OSV API returned HTTP {exc.code}"
        ) from exc

    except (URLError, TimeoutError) as exc:
        raise RuntimeError(
            "Unable to connect to OSV database"
        ) from exc

    except (ValueError, UnicodeError) as exc:
        raise RuntimeError(
            "Invalid OSV API response"
        ) from exc

    if not isinstance(result, dict):
        raise RuntimeError("Unexpected OSV response")

    vulnerabilities = result.get("vulns", [])

    if not isinstance(vulnerabilities, list):
        raise RuntimeError("Invalid vulnerability data")

    return [
        item for item in vulnerabilities
        if isinstance(item, dict)
        and not item.get("withdrawn")
    ]
