import re

LICENSES = {
    "MIT": ("MIT", "Permissive"),
    "Apache-2.0": ("Apache-2.0", "Permissive"),
    "BSD-2-Clause": ("BSD-2-Clause", "Permissive"),
    "BSD-3-Clause": ("BSD-3-Clause", "Permissive"),
    "ISC": ("ISC", "Permissive"),
    "MPL-2.0": ("MPL-2.0", "Weak Copyleft"),
    "LGPL-2.1-only": ("LGPL-2.1-only", "Weak Copyleft"),
    "LGPL-3.0-only": ("LGPL-3.0-only", "Weak Copyleft"),
    "GPL-2.0-only": ("GPL-2.0-only", "Strong Copyleft"),
    "GPL-3.0-only": ("GPL-3.0-only", "Strong Copyleft"),
    "AGPL-3.0-only": ("AGPL-3.0-only", "Network Copyleft"),
    "Unlicense": ("Unlicense", "Permissive"),
    "CC0-1.0": ("CC0-1.0", "Permissive"),
}


def classify_license(value):
    if not isinstance(value, str) or not value.strip():
        return {
            "spdx_id": None,
            "category": "Unknown",
            "risk": "Review Required",
            "status": "unknown"
        }

    value = value.strip()

    if value in LICENSES:
        spdx_id, category = LICENSES[value]

        return {
            "spdx_id": spdx_id,
            "category": category,
            "risk": (
                "Review Obligations"
                if category != "Permissive"
                else "Low"
            ),
            "status": "identified"
        }

    # Recognize simple, unambiguous aliases.
    aliases = {
        "Apache 2.0": "Apache-2.0",
        "Apache License 2.0": "Apache-2.0",
        "BSD": "BSD-3-Clause",
        "GPL-3.0": "GPL-3.0-only",
        "GPL-2.0": "GPL-2.0-only",
        "AGPL-3.0": "AGPL-3.0-only",
        "MPL-2.0": "MPL-2.0",
    }

    normalized = aliases.get(value)

    if normalized in LICENSES:
        return classify_license(normalized)

    # Compound expressions need a dedicated SPDX expression review.
    if re.search(r'\b(AND|OR|WITH)\b|[()]', value):
        return {
            "spdx_id": None,
            "category": "Multiple Licenses",
            "risk": "Review Required",
            "status": "expression_requires_review"
        }

    return {
        "spdx_id": None,
        "category": "Unknown",
        "risk": "Review Required",
        "status": "unrecognized"
    }
