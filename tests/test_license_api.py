from fastapi.testclient import TestClient

from backend.app.main import app
from ai_engine.dependencies import license_scanner


client = TestClient(app)


def test_license_scan_success(monkeypatch):
    monkeypatch.setattr(
        license_scanner,
        "fetch_license_metadata",
        lambda *args: {
            "license": "MIT",
            "status": "identified"
        }
    )

    response = client.post(
        "/api/v1/dependencies/license-scan",
        json={
            "filename": "requirements.txt",
            "content": "requests==2.31.0",
            "max_packages": 5
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["summary"]["total_packages"] == 1
    assert data["summary"]["identified_licenses"] == 1
    assert data["packages"][0]["spdx_id"] == "MIT"


def test_license_scan_invalid_manifest():
    response = client.post(
        "/api/v1/dependencies/license-scan",
        json={
            "filename": "unknown.txt",
            "content": "invalid",
            "max_packages": 5
        }
    )

    assert response.status_code == 400


def test_license_scan_validation():
    response = client.post(
        "/api/v1/dependencies/license-scan",
        json={
            "filename": "requirements.txt",
            "content": "requests==2.31.0",
            "max_packages": 500
        }
    )

    assert response.status_code == 422
