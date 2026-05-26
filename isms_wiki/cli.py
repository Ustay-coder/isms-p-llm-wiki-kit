from __future__ import annotations

import argparse
from pathlib import Path

from .generators import generate_controls, generate_evidence, init_workspace, normalize_ocr_jsonl
from .redact import redact_check
from .scanner import gap_static
from .validator import validate_workspace


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="isms-wiki")
    subcommands = parser.add_subparsers(dest="command", required=True)

    init_parser = subcommands.add_parser("init", help="Create a private wiki workspace skeleton.")
    init_parser.add_argument("path", type=Path)

    ingest_parser = subcommands.add_parser("ingest-ocr-jsonl", help="Normalize locally generated OCR JSONL.")
    ingest_parser.add_argument("--input", required=True, type=Path)
    ingest_parser.add_argument("--output", required=True, type=Path)
    ingest_parser.add_argument("--source-id")

    controls_parser = subcommands.add_parser("generate-controls", help="Generate control registry and notes.")
    controls_parser.add_argument("--controls", required=True, type=Path)
    controls_parser.add_argument("--ocr", type=Path)
    controls_parser.add_argument("--out", required=True, type=Path)

    evidence_parser = subcommands.add_parser("generate-evidence", help="Generate evidence requirements.")
    evidence_parser.add_argument("--controls", required=True, type=Path)
    evidence_parser.add_argument("--assets", required=True, type=Path)
    evidence_parser.add_argument("--out", required=True, type=Path)

    gap_parser = subcommands.add_parser("gap-static", help="Generate static gap assessment overlay.")
    gap_parser.add_argument("--repo", required=True, type=Path)
    gap_parser.add_argument("--evidence", required=True, type=Path)
    gap_parser.add_argument("--out", required=True, type=Path)

    validate_parser = subcommands.add_parser("validate", help="Validate a wiki workspace.")
    validate_parser.add_argument("path", type=Path)

    redact_parser = subcommands.add_parser("redact-check", help="Fail if public-unsafe strings are found.")
    redact_parser.add_argument("path", type=Path)
    redact_parser.add_argument("--deny", action="append", default=[])

    args = parser.parse_args(argv)

    if args.command == "init":
        init_workspace(args.path)
        print(f"created workspace: {args.path}")
        return 0
    if args.command == "ingest-ocr-jsonl":
        count = normalize_ocr_jsonl(args.input, args.output, args.source_id)
        print(f"normalized OCR rows: {count}")
        return 0
    if args.command == "generate-controls":
        count = generate_controls(args.controls, args.ocr, args.out)
        print(f"generated controls: {count}")
        return 0
    if args.command == "generate-evidence":
        evidence_count, control_count = generate_evidence(args.controls, args.assets, args.out)
        print(f"generated evidence requirements: {evidence_count}")
        print(f"generated control maps: {control_count}")
        return 0
    if args.command == "gap-static":
        assessment_count, summary_count = gap_static(args.repo, args.evidence, args.out)
        print(f"generated gap assessments: {assessment_count}")
        print(f"generated control summaries: {summary_count}")
        return 0
    if args.command == "validate":
        errors = validate_workspace(args.path)
        if errors:
            for error in errors:
                print(error)
            return 1
        print("validation passed")
        return 0
    if args.command == "redact-check":
        findings = redact_check(args.path, args.deny)
        if findings:
            for finding in findings:
                print(finding)
            return 1
        print("redaction check passed")
        return 0
    parser.error("unhandled command")
    return 2
