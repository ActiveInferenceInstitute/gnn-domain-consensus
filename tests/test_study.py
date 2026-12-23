import json
import tempfile
import unittest
from pathlib import Path

from consensus_study import study
from consensus_study.core import HELD_OUT_PATTERNS, PATTERNS, POLICIES, WORLDS_PER_PATTERN


class ConsensusStudyTests(unittest.TestCase):
    def test_protocol_declares_held_out_patterns_and_reference_gate(self):
        protocol = study.collect_protocol()
        self.assertEqual(protocol["reference_protocol"]["held_out_patterns"], list(HELD_OUT_PATTERNS))
        self.assertEqual(protocol["reference_protocol"]["development_pattern"], "fast")
        self.assertEqual(set(protocol["predictors"]) - {"probe_prior_strength", "outcome_bins", "score"}, set(POLICIES))
        self.assertIn("local_observation_boundary", protocol["reference_protocol"])
        self.assertEqual(protocol["reference_protocol"]["worlds_per_pattern"], WORLDS_PER_PATTERN)

    def test_generate_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "evidence"
            study.generate_all(target)
            analysis = json.loads((target / "analysis.json").read_text())
            gate = analysis["gate_checks"]
            self.assertTrue(gate["pilot_gate_satisfied"])
            self.assertTrue(gate["reference_local_check_passed"])
            self.assertTrue(gate["distributions_normalized"])
            self.assertTrue(gate["all_log_scores_finite"])
            self.assertEqual(gate["rows"], len(PATTERNS) * WORLDS_PER_PATTERN * len(POLICIES))
            self.assertEqual(gate["fixed_time_matches_dev_distribution_sum"], 1.0)
            self.assertEqual(set(analysis["held_out_combined"]), set(POLICIES))
            old = study.EVIDENCE_DIR
            try:
                study.EVIDENCE_DIR = target
                result = study.verify_existing()
                self.assertTrue(result["ok"])
                self.assertEqual(result["replayed_files"], 5)
            finally:
                study.EVIDENCE_DIR = old


if __name__ == "__main__":
    unittest.main()
