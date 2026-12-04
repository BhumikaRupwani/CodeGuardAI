import json
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

REQUEST_TIMEOUT = 15
MAX_RESPONSE_SIZE = 2_000_000


def fetch_license_metadata(name, version, ecosystem):
    if not name or not version:
        raise ValueError("Package name and version required")

    if ecosystem == "PyPI":
        url = (
            f"https://pypi.org/pypi/"
            f"{quote(name, safe='')}/"
            f"{quote(version, safe='')}/json"
        )

    elif ecosystem == "npm":
        package = quote(name, safe="@/")
        package_version = quote(version, safe="")
        url = (
            f"https://registry.npmjs.org/"
            f"{package}/{package_version}"
        )

    else:
        raise ValueError("Unsupported package ecosystem")

    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "CodeGuardAI"
        }
    )

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            raw = response.read(MAX_RESPONSE_SIZE + 1)

        if len(raw) > MAX_RESPONSE_SIZE:
            raise RuntimeError("License metadata response too large")

        result = json.loads(raw)

    except HTTPError as exc:
        raise RuntimeError(
            f"Package registry returned HTTP {exc.code}"
        ) from exc

    except (URLError, TimeoutError) as exc:
        raise RuntimeError(
            "Unable to connect to package registry"
        ) from exc

    except (ValueError, UnicodeError) as exc:
        raise RuntimeError(
            "Invalid package registry response"
        ) from exc

    if not isinstance(result, dict):
        raise RuntimeError("Unexpected package metadata")

    if ecosystem == "PyPI":
        info = result.get("info", {})
        license_value = (
            info.get("license_expression")
            or info.get("license")
        )

        if not isinstance(license_value, str) or not license_value.strip():
            classifiers = info.get("classifiers", [])
            license_classifiers = [
                item.split(" :: ")[-1]
                for item in classifiers
                if isinstance(item, str)
                and item.startswith("License :: OSI Approved :: ")
            ]
            license_value = (
                license_classifiers[0]
                if len(license_classifiers) == 1
                else None
            )
    else:
        license_value = result.get("license")

    if isinstance(license_value, dict):
        license_value = license_value.get("type")

    if not isinstance(license_value, str):
        license_value = None

    return {
        "package": name,
        "version": version,
        "ecosystem": ecosystem,
        "license": license_value,
        "metadata_source": (
            "PyPI" if ecosystem == "PyPI"
            else "npm registry"
        ),
        "status": (
            "identified" if license_value
            else "unknown"
        )
    }
