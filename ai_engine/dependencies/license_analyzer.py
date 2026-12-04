from collections import Counter

from ai_engine.dependencies.license_classifier import classify_license


def analyze_licenses(packages):
    results = []
    findings = []
    category_counts = Counter()
    unknown_packages = 0
    review_packages = 0

    for package in packages:
        if not isinstance(package, dict):
            continue

        name = package.get("package") or package.get("name")
        version = package.get("version")
        license_value = package.get("license")

        classification = classify_license(license_value)

        result = {
            "package": name,
            "version": version,
            "license": license_value,
            **classification
        }

        results.append(result)
        category_counts[classification["category"]] += 1

        finding = None

        if classification["status"] == "unknown":
            unknown_packages += 1
            finding = "License metadata is missing."

        elif classification["status"] == "unrecognized":
            review_packages += 1
            finding = "License identifier requires manual verification."

        elif classification["status"] == "expression_requires_review":
            review_packages += 1
            finding = "Compound license expression requires review."

        elif classification["category"] in {
            "Weak Copyleft",
            "Strong Copyleft",
            "Network Copyleft"
        }:
            review_packages += 1
            finding = (
                "Review applicable license obligations "
                "before distribution or deployment."
            )

        if finding:
            findings.append({
                "package": name,
                "version": version,
                "license": license_value,
                "category": classification["category"],
                "finding": finding,
                "status": "review_required"
            })

    total = len(results)

    return {
        "summary": {
            "total_packages": total,
            "identified_licenses": sum(
                item["status"] == "identified"
                for item in results
            ),
            "unknown_licenses": unknown_packages,
            "packages_requiring_review": review_packages,
            "license_distribution": dict(category_counts),
            "coverage_percent": (
                round(
                    (total - unknown_packages) / total * 100,
                    2
                ) if total else 0
            )
        },
        "packages": results,
        "findings": findings
    }
