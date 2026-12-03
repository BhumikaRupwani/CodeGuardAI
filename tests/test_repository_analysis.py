import base64
import pytest

from ai_engine.repository.github_parser import parse_github_url
from ai_engine.repository.file_discovery import (
    detect_language,
    file_priority
)
from ai_engine.repository.security_score import (
    calculate_security_score
)
from ai_engine.repository.repository_analyzer import (
    analyze_source_file
)
from ai_engine.repository import source_loader
from ai_engine.repository import repository_analyzer

from fastapi.testclient import TestClient
from backend.app.main import app


def test_valid_repository():
    result = parse_github_url(
        "https://github.com/pallets/flask"
    )
    assert result["full_name"] == "pallets/flask"


def test_git_suffix():
    result = parse_github_url(
        "https://github.com/pallets/flask.git"
    )
    assert result["repository"] == "flask"


@pytest.mark.parametrize("url", [
    "https://example.com/user/repo",
    "http://github.com/user/repo",
    "https://github.com/user",
    "https://github.com/user/repo/issues",
    "https://github.com/user/repo?test=1",
    "invalid-url",
])
def test_invalid_repository(url):
    assert parse_github_url(url) is None


def test_python_detection():
    assert detect_language("app.py") == "python"


def test_javascript_detection():
    assert detect_language("index.js") == "javascript"


def test_unsupported_language():
    assert detect_language("README.md") is None


def test_file_priority():
    files = [
        {"path": "docs/conf.py"},
        {"path": "src/app/auth.py"},
    ]
    assert sorted(files, key=file_priority)[0]["path"] == (
        "src/app/auth.py"
    )


def test_clean_security_score():
    result = calculate_security_score({
        "analyzed_files": 5,
        "supported_files": 5,
        "severity_counts": {},
        "total_issues": 0
    })
    assert result["score"] == 100
    assert result["grade"] == "A"


def test_critical_security_risk():
    result = calculate_security_score({
        "analyzed_files": 5,
        "supported_files": 10,
        "severity_counts": {"critical": 2},
        "total_issues": 2,
        "partial_analysis": True
    })
    assert result["risk_level"] == "Critical"
    assert result["score"] < 100
    assert result["coverage_percent"] == 50


def test_empty_security_score():
    result = calculate_security_score({
        "analyzed_files": 0
    })
    assert result["score"] is None


def test_python_source_analysis():
    result = analyze_source_file({
        "path": "app.py",
        "language": "python",
        "size": 100,
        "code": 'eval("2+2")\nx = 10 / 0'
    })
    assert result["issue_count"] > 0


def test_javascript_source_analysis():
    result = analyze_source_file({
        "path": "index.js",
        "language": "javascript",
        "size": 100,
        "code": 'eval("2+2");'
    })
    assert result["issue_count"] > 0


def test_source_decoding(monkeypatch):
    code = b"print('hello')"

    monkeypatch.setattr(
        source_loader,
        "github_request",
        lambda endpoint: {
            "size": len(code),
            "encoding": "base64",
            "content": base64.b64encode(code).decode()
        }
    )

    result = source_loader.load_source_code(
        "owner/repo", "a" * 40
    )
    assert result == code.decode()


def test_invalid_sha():
    with pytest.raises(ValueError):
        source_loader.load_source_code(
            "owner/repo", "invalid"
        )


def test_repository_analysis(monkeypatch):
    metadata = {"full_name": "owner/repo"}

    monkeypatch.setattr(
        repository_analyzer,
        "discover_repository_files",
        lambda url: {
            "repository": metadata,
            "total_supported_files": 2,
            "selected_files": [],
            "truncated": False
        }
    )

    monkeypatch.setattr(
        repository_analyzer,
        "load_repository_sources",
        lambda discovery, max_files: {
            "repository": metadata,
            "sources": [{
                "path": "app.py",
                "language": "python",
                "size": 50,
                "code": 'eval("2+2")'
            }],
            "errors": [],
            "loaded_files": 1,
            "failed_files": 0
        }
    )

    result = repository_analyzer.analyze_repository(
        "https://github.com/owner/repo"
    )

    assert result["summary"]["analyzed_files"] == 1
    assert result["summary"]["total_issues"] > 0
    assert result["summary"]["partial_analysis"] is True
    assert result["security"]["coverage_percent"] == 50


def test_invalid_repository_api():
    client = TestClient(app)
    response = client.post(
        "/api/v1/repository/analyze",
        json={"url": "https://example.com/user/repo"}
    )
    assert response.status_code == 400


def test_invalid_scan_limit():
    client = TestClient(app)
    response = client.post(
        "/api/v1/repository/analyze",
        json={
            "url": "https://github.com/pallets/flask",
            "max_files": 100
        }
    )
    assert response.status_code == 422
