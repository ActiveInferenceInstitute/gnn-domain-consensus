"""The evidence gate must read the pilot verdict, not only the hashes."""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_checker():
    path = ROOT / "scripts" / "check_evidence.py"
    spec = importlib.util.spec_from_file_location("check_evidence", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class EvidenceGateTests(unittest.TestCase):
    def setUp(self):
        self.checker = load_checker()

    def run_against(self, root: Path) -> tuple[int, str]:
        self.checker.ROOT = root
        buffer = io.StringIO()
        with contextlib.redirect_stderr(buffer):
            code = self.checker.main()
        return code, buffer.getvalue()

    def test_committed_evidence_passes(self):
        code, message = self.run_against(ROOT)
        self.assertEqual(code, 0, message)

    def test_verdict_that_says_the_gate_failed_is_rejected(self):
        """A hash-consistent manifest used to pass even when the analysis said the gate failed."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copytree(ROOT / "evidence", root / "evidence")
            analysis_path = root / "evidence" / "analysis.json"
            analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
            analysis["gate_checks"]["pilot_gate_satisfied"] = False
            analysis_path.write_text(
                json.dumps(analysis, indent=2, sort_keys=True, allow_nan=False) + "\n",
                encoding="utf-8",
            )
            manifest_path = root / "evidence" / "manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["evidence_files"]["analysis.json"]["sha256"] = sha(analysis_path)
            manifest_path.write_text(
                json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n",
                encoding="utf-8",
            )
            code, message = self.run_against(root)
        self.assertEqual(code, 1)
        self.assertIn("pilot gate is not satisfied", message)


if __name__ == "__main__":
    unittest.main()
