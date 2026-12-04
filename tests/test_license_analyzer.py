from ai_engine.dependencies.license_analyzer import analyze_licenses


def test_permissive_license():
    result = analyze_licenses([
        {
            "package": "requests",
            "version": "2.31.0",
            "license": "Apache-2.0"
        }
    ])

    assert result["summary"]["total_packages"] == 1
    assert result["summary"]["identified_licenses"] == 1
    assert result["summary"]["packages_requiring_review"] == 0


def test_copyleft_review():
    result = analyze_licenses([
        {
            "package": "example",
            "version": "1.0.0",
            "license": "GPL-3.0-only"
        }
    ])

    assert result["summary"]["packages_requiring_review"] == 1
    assert result["findings"][0]["status"] == "review_required"


def test_unknown_license():
    result = analyze_licenses([
        {
            "package": "unknown-package",
            "version": "1.0.0",
            "license": None
        }
    ])

    assert result["summary"]["unknown_licenses"] == 1
    assert result["summary"]["coverage_percent"] == 0


def test_multiple_packages():
    result = analyze_licenses([
        {"package": "a", "version": "1.0", "license": "MIT"},
        {"package": "b", "version": "2.0", "license": "GPL-3.0-only"},
        {"package": "c", "version": "3.0", "license": None}
    ])

    assert result["summary"]["total_packages"] == 3
    assert result["summary"]["identified_licenses"] == 2
    assert result["summary"]["unknown_licenses"] == 1
    assert result["summary"]["packages_requiring_review"] == 1


def test_empty_packages():
    result = analyze_licenses([])

    assert result["summary"]["total_packages"] == 0
    assert result["summary"]["coverage_percent"] == 0


def test_invalid_package_entries():
    result = analyze_licenses([None, "invalid", {}])

    assert result["summary"]["total_packages"] == 1
    assert result["summary"]["unknown_licenses"] == 1
