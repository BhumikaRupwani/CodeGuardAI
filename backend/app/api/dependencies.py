from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ai_engine.dependencies.scanner import scan_dependencies
from ai_engine.dependencies.license_scanner import scan_dependency_licenses

router = APIRouter(
    prefix="/dependencies",
    tags=["Dependency Security"]
)


class DependencyScanRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1, max_length=2000000)
    max_packages: int = Field(default=50, ge=1, le=100)


@router.get("/status")
def dependency_status():
    return {
        "status": "ready",
        "provider": "OSV",
        "ecosystems": ["PyPI", "npm"],
        "supported_manifests": [
            "requirements.txt",
            "package.json",
            "package-lock.json"
        ],
        "max_packages": 100
    }


@router.post("/scan")
def dependency_scan(request: DependencyScanRequest):
    try:
        return scan_dependencies(
            content=request.content,
            filename=request.filename,
            max_packages=request.max_packages
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc


class LicenseScanRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1, max_length=2000000)
    max_packages: int = Field(default=50, ge=1, le=100)


@router.post("/license-scan")
def dependency_license_scan(request: LicenseScanRequest):
    try:
        return scan_dependency_licenses(
            content=request.content,
            filename=request.filename,
            max_packages=request.max_packages
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc



from ai_engine.dependencies.repository_scanner import (
    scan_repository_dependencies
)
from ai_engine.repository.github_parser import parse_github_url


class RepositoryDependencyRequest(BaseModel):
    url: str = Field(min_length=1, max_length=300)
    max_manifests: int = Field(default=3, ge=1, le=5)
    max_packages: int = Field(default=10, ge=1, le=20)


@router.post("/repository")
def repository_dependency_scan(
    request: RepositoryDependencyRequest
):
    if not parse_github_url(request.url):
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub repository URL"
        )

    try:
        return scan_repository_dependencies(
            url=request.url,
            max_manifests=request.max_manifests,
            max_packages=request.max_packages
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc
