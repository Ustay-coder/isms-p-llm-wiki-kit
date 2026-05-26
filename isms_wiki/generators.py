from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from .io import load_jsonl, write_jsonl, write_text
from .model import slug


STANDARD_DIRS = [
    "00_index",
    "01_controls",
    "02_assets",
    "03_source",
    "04_evidence",
    "05_gap",
    "06_risks",
    "07_runbooks",
]


def init_workspace(path: Path) -> None:
    for name in STANDARD_DIRS:
        (path / name).mkdir(parents=True, exist_ok=True)
    write_text(
        path / "00_index" / "index.md",
        "# ISMS-P LLM Wiki\n\nRead order: source -> controls -> assets -> evidence -> gap -> risks -> runbooks.\n",
    )


def normalize_ocr_jsonl(input_path: Path, output_path: Path, source_id: str | None = None) -> int:
    rows = []
    for index, row in enumerate(load_jsonl(input_path), start=1):
        text = str(row.get("ocr_text") or row.get("text") or "")
        rows.append(
            {
                "source_id": source_id or row.get("source_id") or "local-source",
                "page": row.get("page") or index,
                "section_guess": row.get("section_guess") or "",
                "detected_control_ids": row.get("detected_control_ids") or [],
                "ocr_quality": row.get("ocr_quality") or "unknown",
                "char_count": len(text),
                "ocr_text": text,
            }
        )
    write_jsonl(output_path, rows)
    return len(rows)


def generate_controls(controls_path: Path, ocr_path: Path | None, out_dir: Path) -> int:
    controls = load_jsonl(controls_path)
    source_pages: dict[str, list[int]] = defaultdict(list)
    if ocr_path and ocr_path.exists():
        for row in load_jsonl(ocr_path):
            for control_id in row.get("detected_control_ids", []):
                source_pages[str(control_id)].append(int(row.get("page", 0)))
    normalized = []
    notes_dir = out_dir / "controls"
    for row in controls:
        item = {
            "control_id": row["control_id"],
            "name": row["name"],
            "part": row.get("part", ""),
            "domain_id": row.get("domain_id", ""),
            "domain_name": row.get("domain_name", ""),
            "status": row.get("status", "needs_review"),
            "source_pages": sorted(set(source_pages.get(row["control_id"], row.get("source_pages", [])))),
            "notes": row.get("notes", ""),
        }
        normalized.append(item)
        write_text(notes_dir / f"{item['control_id']}_{slug(item['name'])}.md", control_note(item))
    write_jsonl(out_dir / "controls.jsonl", normalized)
    return len(normalized)


def control_note(row: dict) -> str:
    pages = ", ".join(str(page) for page in row.get("source_pages", [])) or "private source not linked"
    return f"""---
control_id: {row['control_id']}
status: {row['status']}
domain_id: {row.get('domain_id', '')}
---

# {row['control_id']} {row['name']}

## Requirement

Summarize the requirement in your own words. Do not paste long official text here.

## Applicability

Record whether this control is active, reduced, merged, removed, or needs review for your organization.

## Source Pointers

{pages}

## Linked Assets

Add asset IDs after creating the private asset map.

## Evidence

Link evidence requirement IDs and evidence storage locations.

## Gap Notes

Record open questions, missing evidence, and remediation decisions.
"""


def generate_evidence(controls_path: Path, assets_path: Path, out_dir: Path) -> tuple[int, int]:
    controls = load_jsonl(controls_path)
    assets = load_jsonl(assets_path)
    assets_by_control: dict[str, list[dict]] = defaultdict(list)
    for asset in assets:
        for control_id in asset.get("control_ids", []):
            assets_by_control[control_id].append(asset)

    evidence_rows: list[dict] = []
    control_map_rows: list[dict] = []
    notes_dir = out_dir / "controls"
    for control in controls:
        linked_assets = assets_by_control.get(control["control_id"], [])
        rows = evidence_for_control(control, linked_assets)
        evidence_rows.extend(rows)
        control_map_rows.append(
            {
                "control_id": control["control_id"],
                "control_name": control["name"],
                "status": control.get("status", "needs_review"),
                "evidence_ids": [row["evidence_id"] for row in rows],
                "linked_asset_ids": [asset["asset_id"] for asset in linked_assets],
                "note_path": f"controls/{control['control_id']}_{slug(control['name'])}.md",
            }
        )
        write_text(notes_dir / f"{control['control_id']}_{slug(control['name'])}.md", evidence_note(control, rows))

    write_jsonl(out_dir / "evidence_requirements.jsonl", evidence_rows)
    write_jsonl(out_dir / "evidence_control_map.jsonl", control_map_rows)
    write_text(out_dir / "index.md", evidence_index(evidence_rows, control_map_rows))
    return len(evidence_rows), len(control_map_rows)


def evidence_for_control(control: dict, linked_assets: list[dict]) -> list[dict]:
    status = control.get("status", "needs_review")
    if status == "removed":
        templates = [
            ("residual risk review", "risk_review", "manual_review"),
            ("legal or contractual applicability review", "legal_review", "manual_review"),
        ]
    elif status == "merged":
        templates = [
            ("merge target decision", "crosswalk", "manual_review"),
            ("merged evidence mapping", "mapping", "manual_review"),
        ]
    else:
        templates = [
            ("policy and procedure", "policy", "manual_document_review"),
            ("implementation reference", "code_reference", "manual_or_repo_review"),
            ("operating record", "operations_record", "manual_or_system_export"),
            ("periodic review record", "review_record", "manual_review"),
        ]
    rows = []
    for seq, (suffix, evidence_type, collection_method) in enumerate(templates, start=1):
        rows.append(
            {
                "evidence_id": f"EV-{control['control_id']}-{seq:03d}",
                "control_id": control["control_id"],
                "control_name": control["name"],
                "title": f"{control['name']} {suffix}",
                "evidence_type": evidence_type,
                "collection_method": collection_method,
                "owner_role": owner_for(control),
                "refresh_cycle": refresh_cycle_for(evidence_type),
                "retention_period": "3 years",
                "source_system": "private workspace",
                "current_status": "not_checked",
                "automation_candidate": collection_method in {"manual_or_repo_review", "manual_or_system_export"},
                "linked_assets": [
                    {
                        "asset_id": asset["asset_id"],
                        "name": asset["name"],
                        "risk": asset.get("risk", "unknown"),
                        "source_refs": asset.get("source_refs", []),
                    }
                    for asset in linked_assets
                ],
                "acceptance_criteria": "Evidence must identify owner, date, source, scope, and review result.",
            }
        )
    return rows


def owner_for(control: dict) -> str:
    part = str(control.get("part") or "")
    domain = str(control.get("domain_id") or "")
    if part.startswith("3"):
        return "privacy_owner"
    if domain.startswith(("2.5", "2.6", "2.7", "2.8", "2.9", "2.10", "2.11", "2.12")):
        return "engineering_owner"
    return "security_owner"


def refresh_cycle_for(evidence_type: str) -> str:
    if evidence_type in {"policy", "legal_review", "risk_review"}:
        return "annual_or_on_change"
    if evidence_type in {"operations_record", "review_record"}:
        return "quarterly"
    return "on_change"


def evidence_note(control: dict, rows: list[dict]) -> str:
    lines = [f"# {control['control_id']} {control['name']} Evidence\n"]
    for row in rows:
        lines.append(f"- `{row['evidence_id']}` {row['title']} ({row['collection_method']})")
    lines.append("\n## Collection Notes\n\nStore raw proof in a private evidence store, not in a public repository.\n")
    return "\n".join(lines)


def evidence_index(evidence_rows: list[dict], control_map_rows: list[dict]) -> str:
    return (
        "# Evidence Register\n\n"
        f"- Evidence requirements: {len(evidence_rows)}\n"
        f"- Controls: {len(control_map_rows)}\n\n"
        "This register defines what should be collected. It is not proof that evidence exists.\n"
    )
