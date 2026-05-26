from __future__ import annotations

import re


VALID_CONTROL_STATUSES = {"active", "reduced", "merged", "removed", "needs_review"}
VALID_ASSESSMENT_STATUSES = {"available", "partial", "missing", "not_applicable"}


def slug(value: str) -> str:
    value = re.sub(r"[^\w가-힣.-]+", "_", value, flags=re.UNICODE).strip("_")
    return value or "untitled"


def terms_from(*values: str) -> list[str]:
    terms: list[str] = []
    seen: set[str] = set()
    for value in values:
        for part in re.split(r"[^0-9A-Za-z가-힣]+", value or ""):
            if len(part) < 2:
                continue
            lowered = part.lower()
            if lowered not in seen:
                seen.add(lowered)
                terms.append(lowered)
    return terms
