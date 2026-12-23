import math
import unittest

from consensus_study.core import (
    HELD_OUT_PATTERNS,
    HORIZON,
    NO_COMMIT_BIN,
    PATTERNS,
    POLICIES,
    PROBE_COUNTS,
    WORLDS_PER_PATTERN,
    empirical_distribution,
    fixed_development_distribution,
    follower_delays,
    local_observer_known_checks,
    outcome_bin,
    predict_distribution,
    reference_replay,
)


class ConsensusCoreTests(unittest.TestCase):
    def test_known_reference_replay(self):
        checks = local_observer_known_checks()
        self.assertTrue(checks["known_commit_passed"])
        self.assertTrue(checks["known_no_commit_passed"])
        self.assertTrue(checks["local_observations_only"])
        self.assertEqual(reference_replay((2, 5))["commit_time"], 2)
        self.assertEqual(reference_replay((None, 3))["commit_time"], 3)
        self.assertIsNone(reference_replay((None, None))["commit_time"])
        self.assertEqual(reference_replay((None, None))["no_commit_by_horizon"], 1)
        self.assertEqual(reference_replay((2, 5))["quorum"], 2)
        self.assertEqual(reference_replay((2, 5))["replica_count"], 3)

    def test_outcomes_and_delay_patterns(self):
        self.assertEqual(outcome_bin((1, 5)), 1)
        self.assertEqual(outcome_bin((None, 5)), 5)
        self.assertEqual(outcome_bin((None, None)), NO_COMMIT_BIN)
        self.assertEqual(PATTERNS, ("fast", "slow", "burst_tail", "partition"))
        self.assertEqual(HELD_OUT_PATTERNS, ("slow", "burst_tail", "partition"))
        for pattern in PATTERNS:
            self.assertEqual(follower_delays(pattern, 3), follower_delays(pattern, 3))
            delays = follower_delays(pattern, 3)
            for d in delays:
                self.assertTrue(d is None or 1 <= d <= HORIZON)

    def test_fixed_and_empirical_distributions_normalized(self):
        fixed = fixed_development_distribution()
        self.assertEqual(len(fixed), HORIZON + 1)
        self.assertAlmostEqual(sum(fixed), 1.0, places=9)
        self.assertTrue(all(p > 0 for p in fixed))
        probes = predict_distribution("slow", 4, "empirical_poll2")[0]
        self.assertAlmostEqual(sum(probes), 1.0, places=9)
        partition = predict_distribution("partition", 4, "empirical_poll4")[0]
        self.assertAlmostEqual(sum(partition), 1.0, places=9)
        self.assertGreater(partition[-1], partition[0])

    def test_policy_probe_counts_and_validity(self):
        for policy in POLICIES:
            dist, messages = predict_distribution("burst_tail", 5, policy)
            self.assertEqual(messages, PROBE_COUNTS[policy])
            self.assertEqual(len(dist), HORIZON + 1)
            self.assertAlmostEqual(sum(dist), 1.0, places=9)
            self.assertTrue(all(math.isfinite(p) and p >= 0 for p in dist))
        with self.assertRaises(ValueError):
            predict_distribution("fast", 0, "unknown")
        with self.assertRaises(ValueError):
            follower_delays("unknown", 0)

    def test_empirical_smoothing_handles_partition(self):
        dist = empirical_distribution([None, None, None, None])
        self.assertGreater(dist[-1], dist[0])
        self.assertAlmostEqual(sum(dist), 1.0, places=9)


if __name__ == "__main__":
    unittest.main()
