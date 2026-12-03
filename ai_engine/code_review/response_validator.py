import json

VALID_RISK_LEVELS = {
    "low", "medium", "high", "critical"
}

REQUIRED_FINDING_FIELDS = {
    "title",
    "explanation",
    "impact",
    "recommendation",
    "corrected_code"
}


def validate_ai_response(response):
    if not isinstance(response, str):
        return None

    if len(response) > 100000:
        return None

    response = response.strip()

    if response.startswith("```"):
        lines = response.splitlines()
        if lines[-1].strip() == "```":
            response = "\n".join(lines[1:-1])

    try:
        data = json.loads(response)
    except (ValueError, TypeError, RecursionError):
        return None

    if not isinstance(data, dict):
        return None

    summary = data.get("summary")
    risk = data.get("risk_level")
    findings = data.get("findings")
    practices = data.get("best_practices")

    if not isinstance(summary, str) or not summary.strip():
        return None

    if not isinstance(risk, str):
        return None

    risk = risk.strip().lower()

    if risk not in VALID_RISK_LEVELS:
        return None

    if not isinstance(findings, list):
        return None

    if not isinstance(practices, list):
        return None

    for finding in findings:
        if not isinstance(finding, dict):
            return None

        if not REQUIRED_FINDING_FIELDS.issubset(finding):
            return None

        if not all(
            isinstance(finding[field], str)
            for field in REQUIRED_FINDING_FIELDS
        ):
            return None

    if not all(isinstance(item, str) for item in practices):
        return None

    return {
        "summary": summary,
        "risk_level": risk,
        "findings": findings,
        "best_practices": practices
    }
