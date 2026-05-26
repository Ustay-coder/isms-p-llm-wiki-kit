from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from isms_wiki.io import load_jsonl, write_jsonl
from isms_wiki.validator import validate_rows


class JsonlAndValidationTest(unittest.TestCase):
    def test_jsonl_round_trip_preserves_korean_and_ignores_blank_lines(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "rows.jsonl"
            write_jsonl(path, [{"name": "개인정보"}, {"name": "암호화"}])
            path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")

            self.assertEqual(load_jsonl(path), [{"name": "개인정보"}, {"name": "암호화"}])

    def test_control_validation_rejects_invalid_status(self) -> None:
        errors = validate_rows(
            "controls",
            [
                {
                    "control_id": "DEMO-1",
                    "name": "Demo",
                    "domain_id": "1",
                    "part": "1",
                    "status": "bad",
                }
            ],
        )

        self.assertTrue(any("invalid status" in error for error in errors))

    def test_gap_validation_requires_sources_for_available(self) -> None:
        errors = validate_rows(
            "gap",
            [
                {
                    "evidence_id": "EV-DEMO-001",
                    "control_id": "DEMO-1",
                    "assessment_status": "available",
                    "confidence": "medium",
                    "assessment_basis": "matched",
                    "matched_sources": [],
                    "missing_evidence": [],
                    "next_action": "",
                }
            ],
        )

        self.assertTrue(any("available rows require matched_sources" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
