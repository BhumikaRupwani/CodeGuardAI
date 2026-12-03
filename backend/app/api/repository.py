from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ai_engine.repository.github_parser import parse_github_url
from ai_engine.repository.repository_analyzer import analyze_repository

router = APIRouter(
    prefix="/repository",
    tags=["Repository Analysis"]
)


class RepositoryAnalysisRequest(BaseModel):
    url: str = Field(min_length=1, max_length=300)
    max_files: int = Field(default=10, ge=1, le=50)


@router.post("/analyze")
def analyze_github_repository(
    request: RepositoryAnalysisRequest
):
    if not parse_github_url(request.url):
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub repository URL."
        )

    try:
        return analyze_repository(
            request.url,
            max_files=request.max_files
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )
