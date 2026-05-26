from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

from .io import load_jsonl, read_text, write_jsonl, write_text
from .model import terms_from


TEXT_EXTENSIONS = {".md", ".txt", ".py", ".js", ".ts", ".tsx", ".json", ".toml", ".yml", ".yaml"}
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__"}


def iter_text_files(root: Path):
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in TEXT_EXTENSIONS:
            yield path


def build_corpus(root: Path) -> list[tuple[Path, str]]:
    corpus: list[tuple[Path, str]] = []
    for path in iter_text_files(root):
        try:
            corpus.append((path, read_text(path).lower()))
        except UnicodeDecodeError:
            continue
    return corpus


def gap_static(repo: Path, evidence_path: Path, out_dir: Path) -> tuple[int, int]:
    evidence_rows = load_jsonl(evidence_path)
    corpus = build_corpus(repo)
    assessments = [assess(row, corpus, repo) for row in evidence_rows]
    summaries = summarize(assessments)
    write_jsonl(out_dir / "gap_assessment.jsonl", assessments)
    write_jsonl(out_dir / "gap_control_summary.jsonl", summaries)
    write_text(out_dir / "index.md", gap_index(assessments, summaries))
    return len(assessments), len(summaries)


def assess(row: dict, corpus: list[tuple[Path, str]], repo: Path) -> dict:
    terms = terms_from(row.get("control_name", ""), row.get("title", ""), row.get("evidence_type", ""))
    matches = []
    for path, text in corpus:
        score = sum(1 for term in terms if term in text)
        if score >= 2:
            matches.append(
                {
                    "type": source_type(path),
                    "path": str(path.relative_to(repo)),
                    "reason": f"matched {score} evidence terms",
                }
            )
        if len(matches) >= 5:
            break

    method = row.get("collection_method", "")
    if row.get("evidence_type") in {"risk_review", "legal_review"} and not matches:
        status = "missing"
        basis = "No static review record matched this residual or legal review evidence."
    elif not matches:
        status = "missing"
        basis = "No matching static source was found."
    elif method in {"manual_or_system_export", "system_export"}:
        status = "partial"
        basis = "Static source exists, but live export or operating record was not checked."
    elif method == "manual_or_repo_review" and any(match["type"] == "test" for match in matches):
        status = "available"
        basis = "Static source and test reference matched the evidence terms."
    else:
        status = "partial"
        basis = "Static source exists, but owner, approval, review date, or operating proof may still be needed."

    return {
        "evidence_id": row["evidence_id"],
        "control_id": row["control_id"],
        "assessment_status": status,
        "confidence": "medium" if matches else "low",
        "assessment_basis": basis,
        "matched_sources": matches,
        "missing_evidence": missing_for(status, method),
        "next_action": next_action_for(status, method),
    }


def source_type(path: Path) -> str:
    parts = set(path.parts)
    if "tests" in parts or "__tests__" in parts:
        return "test"
    if path.suffix.lower() in {".md", ".txt"}:
        return "doc"
    if path.suffix.lower() in {".toml", ".json", ".yml", ".yaml"}:
        return "config"
    return "code"


def missing_for(status: str, method: str) -> list[str]:
    if status == "available":
        return []
    if status == "missing":
        return ["supporting document, code reference, export, or review record"]
    if method in {"manual_or_system_export", "system_export"}:
        return ["live system export", "collector", "collection timestamp", "retention location"]
    return ["owner", "approval date", "review cycle", "evidence storage location"]


def next_action_for(status: str, method: str) -> str:
    if status == "available":
        return "Confirm the matched source remains current during the next review cycle."
    if method in {"manual_or_system_export", "system_export"}:
        return "Collect a live export in the private evidence store and link it to this evidence ID."
    return "Create or link private evidence with owner, date, scope, and review result."


def summarize(assessments: list[dict]) -> list[dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in assessments:
        grouped[row["control_id"]].append(row)
    summaries = []
    for control_id, rows in sorted(grouped.items()):
        counts = Counter(row["assessment_status"] for row in rows)
        if counts.get("missing"):
            status = "missing"
        elif counts.get("partial"):
            status = "partial"
        elif counts.get("available"):
            status = "available"
        else:
            status = "not_applicable"
        summaries.append(
            {
                "control_id": control_id,
                "control_assessment_status": status,
                "evidence_counts": dict(sorted(counts.items())),
                "top_next_actions": [row["next_action"] for row in rows if row["assessment_status"] != "available"][:3],
            }
        )
    return summaries


def gap_index(assessments: list[dict], summaries: list[dict]) -> str:
    counts = Counter(row["assessment_status"] for row in assessments)
    lines = ["# Static Gap Assessment\n"]
    lines.append(f"- Evidence rows: {len(assessments)}")
    lines.append(f"- Control summaries: {len(summaries)}")
    for status, count in sorted(counts.items()):
        lines.append(f"- {status}: {count}")
    lines.append("\nThis is a static overlay. It is not final audit evidence.\n")
    return "\n".join(lines)
