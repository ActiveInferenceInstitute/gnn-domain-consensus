import json
import math
import tempfile
import unittest
from pathlib import Path

from consensus_study import study
from consensus_study.core import HELD_OUT_PATTERNS, HORIZON, PATTERNS, POLICIES, WORLDS_PER_PATTERN


class ConsensusStudyTests(unittest.TestCase):
    def test_protocol_declares_held_out_patterns_and_reference_gate(self):
        protocol = study.collect_protocol()
        self.assertEqual(protocol["reference_protocol"]["held_out_patterns"], list(HELD_OUT_PATTERNS))
        self.assertEqual(protocol["reference_protocol"]["development_pattern"], "fast")
        self.assertEqual(protocol["reference_protocol"]["horizon_ticks"], HORIZON)
        self.assertIn(f"{HORIZON}-step horizon", " ".join(protocol["limitations"]))
        self.assertIn(f"tick 1..{HORIZON} ", protocol["predictors"]["score"])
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

    def test_gate_verdict_is_the_conjunction_of_its_checks(self):
        """The published flag must follow the checks; it used to be a constant True."""
        rows, reference_checks = study.run_all()
        satisfied = study.summarize(rows, reference_checks)["gate_checks"]
        self.assertTrue(satisfied["pilot_gate_satisfied"])

        broken_reference = dict(reference_checks, known_commit_passed=False)
        gate = study.summarize(rows, broken_reference)["gate_checks"]
        self.assertFalse(gate["reference_local_check_passed"])
        self.assertFalse(gate["pilot_gate_satisfied"])

        unnormalized = [dict(row) for row in rows]
        unnormalized[0]["distribution_sum"] = 0.5
        gate = study.summarize(unnormalized, reference_checks)["gate_checks"]
        self.assertFalse(gate["distributions_normalized"])
        self.assertFalse(gate["pilot_gate_satisfied"])

        non_finite = [dict(row) for row in rows]
        non_finite[0]["log_score"] = math.inf
        gate = study.summarize(non_finite, reference_checks)["gate_checks"]
        self.assertFalse(gate["all_log_scores_finite"])
        self.assertFalse(gate["pilot_gate_satisfied"])


if __name__ == "__main__":
    unittest.main()
