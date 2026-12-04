import base64
from copy import deepcopy

import pytest

from ai_engine.dependencies import repository_scanner as repo_scanner


def clean_report(partial=False):
    return {
        "summary": {
            "total_dependencies": 1,
            "scanned_packages": 1,
            "vulnerable_packages": 0,
            "unresolved_packages": 0,
            "failed_packages": 0,
            "skipped_by_limit": 0,
            "total_vulnerabilities": 0,
            "severity_counts": {},
            "partial_scan": partial,
        }
    }


def configure_scan(monkeypatch, manifests, report=None, failures=()):
    monkeypatch.setattr(
        repo_scanner,
        "get_repository_metadata",
        lambda url: {
            "full_name": "test/repository",
            "default_branch": "main",
        },
    )

    monkeypatch.setattr(
        repo_scanner,
        "discover_dependency_files",
        lambda tree: manifests,
    )

    def github_request(path):
        if "/git/trees/" in path:
            return {"tree": [], "truncated": False}

        sha = path.rsplit("/", 1)[-1]

        if sha in failures:
            raise RuntimeError("Simulated GitHub failure")

        content = base64.b64encode(
            b"flask==2.2.2"
        ).decode()

        return {
            "encoding": "base64",
            "content": content,
        }

    monkeypatch.setattr(
        repo_scanner,
        "github_request",
        github_request,
    )

    monkeypatch.setattr(
        repo_scanner,
        "scan_dependencies",
        lambda *args, **kwargs: deepcopy(
            report or clean_report()
        ),
    )


def test_unsupported_manifests_do_not_trigger_partial_scan(monkeypatch):
    manifests = [
        {"path": "README.md", "sha": "readme"},
        {"path": "requirements.txt", "sha": "requirements"},
    ]

    configure_scan(monkeypatch, manifests)

    result = repo_scanner.scan_repository_dependencies(
        "https://github.com/test/repository"
    )

    assert result["summary"]["discovered_manifests"] == 2
    assert result["summary"]["supported_manifests"] == 1
    assert result["summary"]["scanned_manifests"] == 1
    assert result["summary"]["partial_scan"] is False


def test_exceeding_manifest_limit_triggers_partial_scan(monkeypatch):
    manifests = [
        {"path": "requirements.txt", "sha": "requirements"},
        {"path": "package.json", "sha": "package"},
    ]

    configure_scan(monkeypatch, manifests)

    result = repo_scanner.scan_repository_dependencies(
        "https://github.com/test/repository",
        max_manifests=1,
    )

    assert result["summary"]["supported_manifests"] == 2
    assert result["summary"]["scanned_manifests"] == 1
    assert result["summary"]["partial_scan"] is True


def test_failed_manifest_triggers_partial_scan(monkeypatch):
    manifests = [
        {"path": "requirements.txt", "sha": "requirements"},
    ]

    configure_scan(
        monkeypatch,
        manifests,
        failures={"requirements"},
    )

    result = repo_scanner.scan_repository_dependencies(
        "https://github.com/test/repository"
    )

    assert result["summary"]["failed_manifests"] == 1
    assert result["summary"]["scanned_manifests"] == 0
    assert result["summary"]["partial_scan"] is True


def test_incomplete_dependency_scan_propagates_partial_status(monkeypatch):
    manifests = [
        {"path": "requirements.txt", "sha": "requirements"},
    ]

    configure_scan(
        monkeypatch,
        manifests,
        report=clean_report(partial=True),
    )

    result = repo_scanner.scan_repository_dependencies(
        "https://github.com/test/repository"
    )

    assert result["summary"]["scanned_manifests"] == 1
    assert result["summary"]["partial_scan"] is True
