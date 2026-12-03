SEVERITY_WEIGHTS = {
    "critical": 25,
    "high": 15,
    "medium": 7,
    "low": 3,
    "info": 1,
    "unknown": 5
}


def calculate_security_score(summary):
    analyzed_files = summary.get("analyzed_files", 0)
    severity_counts = summary.get("severity_counts", {})
    supported_files = summary.get("supported_files", 0)

    coverage = round(
        analyzed_files / max(supported_files, 1) * 100,
        2
    )

    if analyzed_files == 0:
        return {
            "score": None,
            "grade": "N/A",
            "risk_level": "Unknown",
            "coverage_percent": 0,
            "partial_analysis": True
        }

    penalty = sum(
        SEVERITY_WEIGHTS.get(severity.lower(), 5) * count
        for severity, count in severity_counts.items()
    )

    normalized_penalty = penalty / max(analyzed_files, 1)

    score = round(max(0, min(100, 100 - normalized_penalty)), 2)

    if score >= 90:
        grade = "A"
    elif score >= 80:
        grade = "B"
    elif score >= 70:
        grade = "C"
    elif score >= 60:
        grade = "D"
    else:
        grade = "F"

    if severity_counts.get("critical", 0):
        risk = "Critical"
    elif severity_counts.get("high", 0):
        risk = "High"
    elif severity_counts.get("medium", 0):
        risk = "Moderate"
    elif summary.get("total_issues", 0):
        risk = "Low"
    else:
        risk = "No detected issues"

    return {
        "score": score,
        "grade": grade,
        "risk_level": risk,
        "coverage_percent": coverage,
        "partial_analysis": summary.get(
            "partial_analysis", False
        )
    }
