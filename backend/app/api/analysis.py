from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ai_engine.code_quality.analyzer import analyze_python_code
from ai_engine.code_quality.fixes import get_suggested_fix
from ai_engine.code_quality.recommendations import get_recommendation

router = APIRouter(tags=["Code Analysis"])


class AnalysisRequest(BaseModel):
    code: str = Field(min_length=1, max_length=100000)
    language: str = "python"


@router.post("/analyze")
def analyze_code(request: AnalysisRequest):
    if request.language.lower() != "python":
        raise HTTPException(
            status_code=400,
            detail="Currently, only Python analysis is supported.",
        )

    result = analyze_python_code(request.code)

    for issue in result.get("issues", []):
        issue["suggested_fix"] = get_suggested_fix(issue.get("message", ""))
        issue["recommendation"] = get_recommendation(issue.get("message", ""))

    return result
