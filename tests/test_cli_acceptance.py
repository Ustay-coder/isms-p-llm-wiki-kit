from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "isms_wiki", *args],
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


class CliAcceptanceTest(unittest.TestCase):
    def test_demo_generation_validation_and_gap_static(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            wiki = Path(temp_dir) / "wiki"

            init = run_cli("init", str(wiki))
            self.assertEqual(init.returncode, 0, init.stderr)
            self.assertTrue((wiki / "00_index" / "index.md").exists())

            controls = ROOT / "examples" / "demo-saas" / "controls_seed.jsonl"
            assets = ROOT / "examples" / "demo-saas" / "assets.jsonl"
            evidence_dir = wiki / "04_evidence"
            generated = run_cli("generate-evidence", "--controls", str(controls), "--assets", str(assets), "--out", str(evidence_dir))
            self.assertEqual(generated.returncode, 0, generated.stderr)
            self.assertTrue((evidence_dir / "evidence_requirements.jsonl").exists())

            gap_dir = wiki / "05_gap"
            gap = run_cli(
                "gap-static",
                "--repo",
                str(ROOT / "examples" / "demo-saas"),
                "--evidence",
                str(evidence_dir / "evidence_requirements.jsonl"),
                "--out",
                str(gap_dir),
            )
            self.assertEqual(gap.returncode, 0, gap.stderr)
            self.assertTrue((gap_dir / "gap_assessment.jsonl").exists())

            validate = run_cli("validate", str(wiki))
            self.assertEqual(validate.returncode, 0, validate.stdout + validate.stderr)

    def test_redact_check_flags_constructed_sensitive_term(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir)
            term = "evaluate" + ".club"
            (path / "note.md").write_text(f"do not publish {term}", encoding="utf-8")

            result = run_cli("redact-check", str(path))

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("denied term", result.stdout)


if __name__ == "__main__":
    unittest.main()
