from ai_engine.rag.review_engine import enrich_analysis
from ai_engine.code_quality.javascript_fixes import get_javascript_fix
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ai_engine.code_quality.analyzer import analyze_python_code
from ai_engine.code_quality.javascript_analyzer import analyze_javascript_code
from ai_engine.code_quality.fixes import get_suggested_fix
from ai_engine.code_quality.recommendations import get_recommendation

router = APIRouter(tags=["Code Analysis"])


class AnalysisRequest(BaseModel):
    code: str = Field(min_length=1, max_length=100000)
    language: str = "python"
    ai_review: bool = False


@router.post("/analyze")
def analyze_code(request: AnalysisRequest):
    language = request.language.strip().lower()

    if language == "python":
        result = analyze_python_code(request.code)

    elif language in {"javascript", "js"}:
        result = analyze_javascript_code(request.code)

    else:
        raise HTTPException(
            status_code=400,
            detail="Supported languages: Python and JavaScript.",
        )

    for issue in result.get("issues", []):
        issue["suggested_fix"] = (
            get_javascript_fix(issue.get("message", ""))
            if language in {"javascript", "js"}
            else get_suggested_fix(issue.get("message", ""))
        )
        issue["recommendation"] = get_recommendation(issue.get("message", ""))

    result = enrich_analysis(result)

    if request.ai_review:
        from ai_engine.code_review.generative_engine import (
            generate_ai_review
        )

        result["ai_review"] = generate_ai_review(
            request.code,
            language,
            result
        )

    return result
