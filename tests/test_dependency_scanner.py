import json
import pytest

from fastapi.testclient import TestClient
from backend.app.main import app

from ai_engine.dependencies.discovery import detect_dependency_file
from ai_engine.dependencies.python_parser import parse_requirements
from ai_engine.dependencies.javascript_parser import parse_package_json
from ai_engine.dependencies.lockfile_parser import parse_package_lock
from ai_engine.dependencies.vulnerability import (
    classify_severity,
    normalize_vulnerability
)
from ai_engine.dependencies.recommendations import (
    generate_recommendation
)
from ai_engine.dependencies import scanner


@pytest.mark.parametrize("path,expected", [
    ("backend/requirements.txt", "PyPI"),
    ("frontend/package.json", "npm"),
    ("frontend/package-lock.json", "npm"),
    ("node_modules/package.json", None),
    ("README.md", None),
])
def test_dependency_discovery(path, expected):
    assert detect_dependency_file(path) == expected


def test_python_exact_version():
    result = parse_requirements("Django==4.2.0")
    assert result["dependencies"][0]["name"] == "django"
    assert result["exact_versions"] == 1


def test_python_unresolved_version():
    result = parse_requirements("numpy>=1.24")
    assert result["dependencies"][0]["version"] is None


def test_python_directive():
    result = parse_requirements("-r requirements-dev.txt")
    assert len(result["skipped"]) == 1


def test_npm_exact_version():
    result = parse_package_json(
        '{"dependencies":{"lodash":"4.17.20"}}'
    )
    assert result["exact_versions"] == 1


def test_npm_version_range():
    result = parse_package_json(
        '{"dependencies":{"react":"^18.2.0"}}'
    )
    assert result["exact_versions"] == 0


def test_invalid_package_json():
    with pytest.raises(ValueError):
        parse_package_json("invalid json")


def test_lockfile_dependencies():
    content = json.dumps({
        "lockfileVersion": 3,
        "packages": {
            "": {
                "dependencies": {
                    "express": "^4.18.2"
                }
            },
            "node_modules/express": {
                "version": "4.18.2"
            },
            "node_modules/cookie": {
                "version": "0.5.0"
            }
        }
    })

    result = parse_package_lock(content)

    assert result["direct_dependencies"] == 1
    assert result["transitive_dependencies"] == 1


@pytest.mark.parametrize("score,expected", [
    (9.8, "Critical"),
    (7.5, "High"),
    (5.0, "Medium"),
    (2.0, "Low"),
    (0.0, "None"),
    (None, "Unknown"),
])
def test_severity(score, expected):
    assert classify_severity(score) == expected


def test_cve_extraction():
    result = normalize_vulnerability({
        "id": "TEST-001",
        "aliases": ["CVE-2025-12345"],
        "summary": "Synthetic test advisory"
    })

    assert result["cve_ids"] == ["CVE-2025-12345"]


def test_patch_recommendation():
    vulnerability = {
        "affected": [{
            "package": {
                "name": "lodash",
                "ecosystem": "npm"
            },
            "ranges": [{
                "type": "SEMVER",
                "events": [
                    {"introduced": "0"},
                    {"fixed": "4.17.21"}
                ]
            }]
        }]
    }

    result = generate_recommendation(
        vulnerability, "lodash", "4.17.20", "npm"
    )

    assert result["status"] == "patch_available"
    assert result["fixed_versions"] == ["4.17.21"]


def test_missing_patch():
    result = generate_recommendation(
        {}, "example", "1.0.0", "PyPI"
    )
    assert result["status"] == "manual_review_required"


def test_clean_scan(monkeypatch):
    monkeypatch.setattr(
        scanner,
        "query_vulnerabilities",
        lambda *args: []
    )

    result = scanner.scan_dependencies(
        "example==1.0.0", "requirements.txt"
    )

    assert result["summary"]["scanned_packages"] == 1
    assert result["summary"]["total_vulnerabilities"] == 0
    assert result["summary"]["coverage_percent"] == 100


def test_vulnerable_scan(monkeypatch):
    monkeypatch.setattr(
        scanner,
        "query_vulnerabilities",
        lambda *args: [{
            "id": "TEST-002",
            "summary": "Synthetic vulnerability",
            "database_specific": {
                "severity": "HIGH"
            }
        }]
    )

    result = scanner.scan_dependencies(
        "example==1.0.0", "requirements.txt"
    )

    assert result["summary"]["vulnerable_packages"] == 1
    assert result["summary"]["severity_counts"]["High"] == 1


def test_partial_scan(monkeypatch):
    monkeypatch.setattr(
        scanner,
        "query_vulnerabilities",
        lambda *args: []
    )

    result = scanner.scan_dependencies(
        "flask==2.2.2\nnumpy>=1.24",
        "requirements.txt"
    )

    assert result["summary"]["coverage_percent"] == 50
    assert result["summary"]["partial_scan"] is True


def test_scan_limit(monkeypatch):
    monkeypatch.setattr(
        scanner,
        "query_vulnerabilities",
        lambda *args: []
    )

    result = scanner.scan_dependencies(
        "flask==2.2.2\nrequests==2.31.0",
        "requirements.txt",
        max_packages=1
    )

    assert result["summary"]["skipped_by_limit"] == 1


def test_failed_scan(monkeypatch):
    def fail(*args):
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(
        scanner, "query_vulnerabilities", fail
    )

    result = scanner.scan_dependencies(
        "flask==2.2.2", "requirements.txt"
    )

    assert result["summary"]["failed_packages"] == 1
    assert result["summary"]["scanned_packages"] == 0
    assert result["summary"]["partial_scan"] is True


def test_unsupported_manifest():
    with pytest.raises(ValueError):
        scanner.parse_manifest("example", "README.md")


def test_dependency_status_api():
    client = TestClient(app)
    response = client.get("/api/v1/dependencies/status")

    assert response.status_code == 200
    assert response.json()["provider"] == "OSV"


def test_invalid_scan_limit():
    client = TestClient(app)

    response = client.post(
        "/api/v1/dependencies/scan",
        json={
            "filename": "requirements.txt",
            "content": "flask==2.2.2",
            "max_packages": 101
        }
    )

    assert response.status_code == 422


def test_invalid_repository_url():
    client = TestClient(app)

    response = client.post(
        "/api/v1/dependencies/repository",
        json={"url": "https://example.com/repo"}
    )

    assert response.status_code == 400


def test_poetry_lock_exact_versions():
    from ai_engine.dependencies.lockfile_parser import parse_poetry_lock

    content = '''
[[package]]
name = "Django"
version = "4.2.0"
category = "main"

[[package]]
name = "requests"
version = "2.31.0"
category = "main"
'''

    result = parse_poetry_lock(content)

    assert result["total_dependencies"] == 2
    assert result["exact_versions"] == 2
    assert result["dependencies"][0]["name"] == "django"
    assert result["dependencies"][0]["version"] == "4.2.0"


def test_invalid_poetry_lock():
    from ai_engine.dependencies.lockfile_parser import parse_poetry_lock

    with pytest.raises(ValueError):
        parse_poetry_lock("invalid = [")


def test_poetry_lock_scanner_integration(monkeypatch):
    monkeypatch.setattr(
        scanner,
        "query_vulnerabilities",
        lambda *args: []
    )

    content = '''
[[package]]
name = "requests"
version = "2.31.0"
'''

    result = scanner.scan_dependencies(
        content,
        "poetry.lock"
    )

    assert result["summary"]["total_dependencies"] == 1
    assert result["summary"]["scanned_packages"] == 1
    assert result["summary"]["coverage_percent"] == 100


def test_poetry_lock_discovery():
    assert detect_dependency_file("poetry.lock") == "PyPI"


def test_pipfile_lock_exact_versions():
    from ai_engine.dependencies.lockfile_parser import parse_pipfile_lock

    content = json.dumps({
        "default": {
            "Django": {"version": "==4.2.0"},
            "requests": {"version": "==2.31.0"}
        },
        "develop": {
            "pytest": {"version": "==8.0.0"}
        }
    })

    result = parse_pipfile_lock(content)

    assert result["total_dependencies"] == 3
    assert result["exact_versions"] == 3
    assert result["dependencies"][0]["name"] == "django"


def test_pipfile_lock_unresolved_version():
    from ai_engine.dependencies.lockfile_parser import parse_pipfile_lock

    content = json.dumps({
        "default": {
            "requests": {"version": "*"}
        }
    })

    result = parse_pipfile_lock(content)

    assert result["total_dependencies"] == 0
    assert len(result["skipped"]) == 1


def test_invalid_pipfile_lock():
    from ai_engine.dependencies.lockfile_parser import parse_pipfile_lock

    with pytest.raises(ValueError):
        parse_pipfile_lock("invalid json")


def test_pipfile_lock_scanner_integration(monkeypatch):
    monkeypatch.setattr(
        scanner,
        "query_vulnerabilities",
        lambda *args: []
    )

    content = json.dumps({
        "default": {
            "requests": {"version": "==2.31.0"}
        }
    })

    result = scanner.scan_dependencies(
        content,
        "Pipfile.lock"
    )

    assert result["summary"]["scanned_packages"] == 1
    assert result["summary"]["coverage_percent"] == 100


def test_pipfile_lock_repository_discovery():
    assert detect_dependency_file("Pipfile.lock") == "PyPI"


def test_pyproject_exact_and_optional_dependencies():
    from ai_engine.dependencies.python_parser import parse_pyproject

    content = '''
[project]
name = "example"
dependencies = [
    "requests==2.31.0",
    "numpy>=1.24"
]

[project.optional-dependencies]
dev = [
    "pytest==8.0.0"
]
'''

    result = parse_pyproject(content)

    assert result["project"] == "example"
    assert result["total_dependencies"] == 3
    assert result["exact_versions"] == 2

    assert result["dependencies"][0]["version"] == "2.31.0"
    assert result["dependencies"][1]["version"] is None
    assert result["dependencies"][2]["group"] == "dev"


def test_pyproject_environment_markers():
    from ai_engine.dependencies.python_parser import parse_pyproject

    content = '''
[project]
dependencies = [
    "requests==2.31.0; python_version >= '3.10'"
]
'''

    result = parse_pyproject(content)

    assert result["dependencies"][0]["marker"] is not None
    assert result["exact_versions"] == 1


def test_pyproject_invalid_file():
    from ai_engine.dependencies.python_parser import parse_pyproject

    with pytest.raises(ValueError):
        parse_pyproject("invalid = [")


def test_pyproject_scanner_integration(monkeypatch):
    monkeypatch.setattr(
        scanner,
        "query_vulnerabilities",
        lambda *args: []
    )

    content = '''
[project]
dependencies = ["requests==2.31.0"]
'''

    result = scanner.scan_dependencies(
        content,
        "pyproject.toml"
    )

    assert result["summary"]["scanned_packages"] == 1
    assert result["summary"]["coverage_percent"] == 100


def test_pyproject_discovery():
    assert detect_dependency_file("pyproject.toml") == "PyPI"


def test_yarn_lock_exact_version():
    from ai_engine.dependencies.lockfile_parser import parse_yarn_lock

    content = '''
lodash@^4.17.0:
  version "4.17.21"
  resolved "https://registry.yarnpkg.com/lodash/-/lodash-4.17.21.tgz"
'''

    result = parse_yarn_lock(content)

    assert result["total_dependencies"] == 1
    assert result["dependencies"][0]["name"] == "lodash"
    assert result["dependencies"][0]["version"] == "4.17.21"


def test_yarn_lock_scoped_package():
    from ai_engine.dependencies.lockfile_parser import parse_yarn_lock

    content = '''
"@babel/core@^7.0.0":
  version "7.24.0"
'''

    result = parse_yarn_lock(content)

    assert result["dependencies"][0]["name"] == "@babel/core"


def test_yarn_lock_multiple_selectors():
    from ai_engine.dependencies.lockfile_parser import parse_yarn_lock

    content = '''
lodash@^4.17.0, lodash@^4.17.10:
  version "4.17.21"
'''

    result = parse_yarn_lock(content)

    assert result["total_dependencies"] == 1


def test_yarn_lock_missing_version():
    from ai_engine.dependencies.lockfile_parser import parse_yarn_lock

    content = '''
lodash@^4.17.0:
  resolved "https://example.com/lodash.tgz"
'''

    result = parse_yarn_lock(content)

    assert result["total_dependencies"] == 0
    assert len(result["skipped"]) == 1


def test_yarn_lock_scanner_integration(monkeypatch):
    monkeypatch.setattr(
        scanner,
        "query_vulnerabilities",
        lambda *args: []
    )

    content = '''
lodash@^4.17.0:
  version "4.17.21"
'''

    result = scanner.scan_dependencies(
        content,
        "yarn.lock"
    )

    assert result["summary"]["scanned_packages"] == 1
    assert result["summary"]["coverage_percent"] == 100


def test_yarn_lock_repository_discovery():
    assert detect_dependency_file("yarn.lock") == "npm"


def test_pnpm_v9_exact_and_direct_dependencies():
    from ai_engine.dependencies.lockfile_parser import parse_pnpm_lock

    content = """
lockfileVersion: '9.0'
importers:
  .:
    dependencies:
      lodash:
        specifier: ^4.17.21
        version: 4.17.21
    devDependencies:
      '@types/node':
        specifier: ^20.0.0
        version: 20.11.0
packages:
  lodash@4.17.21:
    resolution:
      integrity: sha512-example
  '@types/node@20.11.0':
    resolution:
      integrity: sha512-example
  is-number@7.0.0:
    resolution:
      integrity: sha512-example
"""

    result = parse_pnpm_lock(content)

    assert result["total_dependencies"] == 3
    assert result["direct_dependencies"] == 2
    assert result["transitive_dependencies"] == 1


def test_pnpm_scoped_package():
    from ai_engine.dependencies.lockfile_parser import parse_pnpm_lock

    content = """
lockfileVersion: '9.0'
packages:
  '@babel/core@7.24.0':
    resolution:
      integrity: sha512-example
"""

    result = parse_pnpm_lock(content)

    assert result["dependencies"][0]["name"] == "@babel/core"
    assert result["dependencies"][0]["version"] == "7.24.0"


def test_pnpm_v6_lockfile():
    from ai_engine.dependencies.lockfile_parser import parse_pnpm_lock

    content = """
lockfileVersion: '6.0'
dependencies:
  lodash:
    specifier: ^4.17.0
    version: 4.17.21
packages:
  /lodash@4.17.21:
    resolution:
      integrity: sha512-example
"""

    result = parse_pnpm_lock(content)

    assert result["total_dependencies"] == 1
    assert result["direct_dependencies"] == 1


def test_pnpm_v5_lockfile():
    from ai_engine.dependencies.lockfile_parser import parse_pnpm_lock

    content = """
lockfileVersion: '5.4'
dependencies:
  lodash:
    version: 4.17.21
packages:
  /lodash/4.17.21:
    resolution:
      integrity: sha512-example
"""

    result = parse_pnpm_lock(content)

    assert result["total_dependencies"] == 1
    assert result["dependencies"][0]["version"] == "4.17.21"


def test_invalid_pnpm_lockfile():
    from ai_engine.dependencies.lockfile_parser import parse_pnpm_lock

    with pytest.raises(ValueError):
        parse_pnpm_lock("packages: [")


def test_pnpm_scanner_integration(monkeypatch):
    monkeypatch.setattr(
        scanner,
        "query_vulnerabilities",
        lambda *args: []
    )

    content = """
lockfileVersion: '9.0'
packages:
  lodash@4.17.21:
    resolution:
      integrity: sha512-example
"""

    result = scanner.scan_dependencies(
        content,
        "pnpm-lock.yaml"
    )

    assert result["summary"]["scanned_packages"] == 1
    assert result["summary"]["coverage_percent"] == 100


def test_pnpm_repository_discovery():
    assert detect_dependency_file("pnpm-lock.yaml") == "npm"
