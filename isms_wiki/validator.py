from __future__ import annotations

from collections import Counter
from pathlib import Path

from .io import load_jsonl
from .model import VALID_ASSESSMENT_STATUSES, VALID_CONTROL_STATUSES


class ValidationError(Exception):
    pass


REQUIRED_FIELDS: dict[str, set[str]] = {
    "controls": {"control_id", "name", "domain_id", "part", "status"},
    "assets": {"asset_id", "name", "risk", "control_ids"},
    "evidence": {"evidence_id", "control_id", "title", "evidence_type", "collection_method", "current_status"},
    "gap": {"evidence_id", "control_id", "assessment_status", "confidence", "assessment_basis"},
}


def validate_rows(kind: str, rows: list[dict]) -> list[str]:
    errors: list[str] = []
    required = REQUIRED_FIELDS[kind]
    ids = Counter()
    for index, row in enumerate(rows, start=1):
        missing = sorted(required - set(row))
        if missing:
            errors.append(f"{kind}:{index}: missing fields: {', '.join(missing)}")
        if kind == "controls":
            ids[row.get("control_id", f"row-{index}")] += 1
            status = row.get("status")
            if status not in VALID_CONTROL_STATUSES:
                errors.append(f"{kind}:{index}: invalid status: {status}")
        elif kind == "assets":
            ids[row.get("asset_id", f"row-{index}")] += 1
            if not isinstance(row.get("control_ids"), list):
                errors.append(f"{kind}:{index}: control_ids must be a list")
        elif kind == "evidence":
            ids[row.get("evidence_id", f"row-{index}")] += 1
        elif kind == "gap":
            ids[row.get("evidence_id", f"row-{index}")] += 1
            status = row.get("assessment_status")
            if status not in VALID_ASSESSMENT_STATUSES:
                errors.append(f"{kind}:{index}: invalid assessment_status: {status}")
            if status == "available" and not row.get("matched_sources"):
                errors.append(f"{kind}:{index}: available rows require matched_sources")
            if status == "missing" and not (row.get("missing_evidence") or row.get("next_action")):
                errors.append(f"{kind}:{index}: missing rows require missing_evidence or next_action")
    for item_id, count in ids.items():
        if count > 1:
            errors.append(f"{kind}: duplicate id: {item_id}")
    return errors


def validate_workspace(path: Path) -> list[str]:
    candidates = [
        ("controls", path / "01_controls" / "controls.jsonl"),
        ("controls", path / "controls.jsonl"),
        ("assets", path / "02_assets" / "assets.jsonl"),
        ("assets", path / "assets.jsonl"),
        ("evidence", path / "04_evidence" / "evidence_requirements.jsonl"),
        ("gap", path / "05_gap" / "gap_assessment.jsonl"),
    ]
    errors: list[str] = []
    found = False
    for kind, file_path in candidates:
        if file_path.exists():
            found = True
            errors.extend(validate_rows(kind, load_jsonl(file_path)))
    if not found:
        errors.append(f"{path}: no known JSONL files found")
    return errors
