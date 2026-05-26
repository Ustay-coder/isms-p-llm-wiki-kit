from __future__ import annotations

from pathlib import Path

from .scanner import SKIP_DIRS, TEXT_EXTENSIONS


DEFAULT_DENYLIST = [
    "evaluate" + ".club",
    "o" + "lim",
    "/Users/" + "jeean",
    "ASSET-" + "EVAL",
    "100931" + "4341151",
    "86e88e" + "b480faac86",
    "gs://evaluate-" + "club",
    "2026_중소기업_ISMS-P_" + "가이드북_google_document_ai_ocr.jsonl",
]


SECRET_HINTS = [
    "api" + "_key",
    "secret" + "_key",
    "private" + "_key",
    "password" + "=",
    "token" + "=",
]


def redact_check(path: Path, extra_terms: list[str] | None = None) -> list[str]:
    terms = [*DEFAULT_DENYLIST, *(extra_terms or []), *SECRET_HINTS]
    findings: list[str] = []
    for file_path in path.rglob("*"):
        if any(part in SKIP_DIRS for part in file_path.parts):
            continue
        if not file_path.is_file() or file_path.suffix.lower() not in TEXT_EXTENSIONS | {""}:
            continue
        try:
            text = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        lowered = text.lower()
        for term in terms:
            if term.lower() in lowered:
                findings.append(f"{file_path}: contains denied term pattern")
                break
    return findings
