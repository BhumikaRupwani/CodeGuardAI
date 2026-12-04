import pytest

from ai_engine.dependencies.license_classifier import classify_license
from ai_engine.dependencies import license_client


@pytest.mark.parametrize("license_id,category", [
    ("MIT", "Permissive"),
    ("Apache-2.0", "Permissive"),
    ("BSD-3-Clause", "Permissive"),
    ("MPL-2.0", "Weak Copyleft"),
    ("GPL-3.0-only", "Strong Copyleft"),
    ("AGPL-3.0-only", "Network Copyleft"),
])
def test_known_licenses(license_id, category):
    result = classify_license(license_id)

    assert result["spdx_id"] == license_id
    assert result["category"] == category
    assert result["status"] == "identified"


def test_unknown_license():
    result = classify_license(None)

    assert result["category"] == "Unknown"
    assert result["risk"] == "Review Required"


def test_unrecognized_license():
    result = classify_license("Custom-License-123")

    assert result["status"] == "unrecognized"


def test_compound_license_expression():
    result = classify_license("MIT OR Apache-2.0")

    assert result["status"] == "expression_requires_review"


def test_license_alias():
    result = classify_license("Apache 2.0")

    assert result["spdx_id"] == "Apache-2.0"


def test_invalid_ecosystem():
    with pytest.raises(ValueError):
        license_client.fetch_license_metadata(
            "example", "1.0.0", "unknown"
        )


def test_missing_package_information():
    with pytest.raises(ValueError):
        license_client.fetch_license_metadata(
            "", "1.0.0", "PyPI"
        )


def test_registry_metadata_pypi(monkeypatch):
    class MockResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def read(self, size):
            return b'{"info":{"license":"MIT"}}'

    monkeypatch.setattr(
        license_client,
        "urlopen",
        lambda *args, **kwargs: MockResponse()
    )

    result = license_client.fetch_license_metadata(
        "requests", "2.31.0", "PyPI"
    )

    assert result["license"] == "MIT"
    assert result["status"] == "identified"


def test_registry_metadata_npm(monkeypatch):
    class MockResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def read(self, size):
            return b'{"license":"ISC"}'

    monkeypatch.setattr(
        license_client,
        "urlopen",
        lambda *args, **kwargs: MockResponse()
    )

    result = license_client.fetch_license_metadata(
        "lodash", "4.17.21", "npm"
    )

    assert result["license"] == "ISC"
    assert result["status"] == "identified"


def test_missing_registry_license(monkeypatch):
    class MockResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def read(self, size):
            return b'{"license":null}'

    monkeypatch.setattr(
        license_client,
        "urlopen",
        lambda *args, **kwargs: MockResponse()
    )

    result = license_client.fetch_license_metadata(
        "example", "1.0.0", "npm"
    )

    assert result["status"] == "unknown"
