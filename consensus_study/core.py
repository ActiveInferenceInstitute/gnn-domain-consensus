"""Three-replica reference protocol replay and commit-time predictors."""

from __future__ import annotations

import math
import random

HORIZON = 12
NO_COMMIT_BIN = HORIZON + 1
PATTERNS = ("fast", "slow", "burst_tail", "partition")
DEV_PATTERN = "fast"
HELD_OUT_PATTERNS = ("slow", "burst_tail", "partition")
POLICIES = ("fixed_time", "empirical_poll2", "empirical_poll4")
PROBE_COUNTS = {"fixed_time": 0, "empirical_poll2": 2, "empirical_poll4": 4}
WORLDS_PER_PATTERN = 128
SEED_BASE = 18100
CATEGORIES = tuple(range(1, HORIZON + 1)) + ("none",)


def sample_delay(pattern: str, rng: random.Random) -> int | None:
    if pattern == "fast":
        return rng.choice((1, 2, 3))
    if pattern == "slow":
        return rng.choice((4, 5, 6, 7))
    if pattern == "burst_tail":
        if rng.random() < 0.8:
            return rng.choice((1, 2, 3))
        return rng.choice((8, 9, 10))
    if pattern == "partition":
        return None
    raise ValueError(f"Unknown delay pattern {pattern}")


def follower_delays(pattern: str, seed: int) -> tuple[int | None, int | None]:
    rng = random.Random(SEED_BASE + PATTERNS.index(pattern) * 100000 + seed * 17)
    return sample_delay(pattern, rng), sample_delay(pattern, rng)


def reference_replay(delays: tuple[int | None, int | None]) -> dict:
    """Reference 3-replica protocol using only leader-local observations."""
    horizon = HORIZON
    local_log = [{"term": 1, "index": 1, "appended_at": 0}]
    ack_events = []
    for follower_id, delay in enumerate(delays, start=1):
        if delay is not None and delay <= horizon:
            ack_events.append({"follower": follower_id, "term": 1, "index": 1, "received_at": delay})
    # Leader commits when its own append plus one follower ack (quorum 2/3) exists.
    commit_time = None
    if ack_events:
        commit_time = min(event["received_at"] for event in ack_events)
        if commit_time < 0 or commit_time > horizon:
            commit_time = None
        elif commit_time == 0:
            commit_time = commit_time
    return {
        "local_log": local_log,
        "ack_events": sorted(ack_events, key=lambda e: (e["received_at"], e["follower"])),
        "commit_time": commit_time,
        "no_commit_by_horizon": int(commit_time is None),
        "quorum": 2,
        "replica_count": 3,
    }


def outcome_bin(delays: tuple[int | None, int | None]) -> int:
    result = reference_replay(delays)
    if result["commit_time"] is None:
        return NO_COMMIT_BIN
    return int(result["commit_time"])


def distribution_from_single(single: dict[int | str, float]) -> list[float]:
    """Commit-time distribution for min of two i.i.d. follower delays (0..H, none)."""
    # Outcome bins 1..H -> indices 0..H-1; no-commit index H.
    probs = [0.0] * (HORIZON + 1)
    survival = {}
    for t in range(1, HORIZON + 1):
        # P(X >= t), treating 'none' as infinity
        ge_t = sum(p for cat, p in single.items() if cat != "none" and int(cat) >= t) + single.get("none", 0.0)
        gt_t = sum(p for cat, p in single.items() if cat != "none" and int(cat) > t) + single.get("none", 0.0)
        probs[t - 1] = max(0.0, ge_t * ge_t - gt_t * gt_t)
    none_prob = single.get("none", 0.0)
    probs[HORIZON] = none_prob * none_prob
    total = sum(probs)
    if total <= 0:
        raise ValueError("Empty distribution")
    return [p / total for p in probs]


def fixed_development_distribution() -> list[float]:
    """Frozen predictor distribution from the fast development pattern."""
    single = {1: 1 / 3, 2: 1 / 3, 3: 1 / 3, "none": 0.0}
    raw = distribution_from_single(single)
    # Tiny floor prevents infinite log loss on held-out slow/partition patterns.
    floor = 1e-9
    smoothed = [max(floor, p) for p in raw]
    total = sum(smoothed)
    return [p / total for p in smoothed]


def empirical_distribution(probes: list[int | None], prior_strength: float = 0.5) -> list[float]:
    counts = {cat: 0 for cat in CATEGORIES}
    for value in probes:
        counts["none" if value is None else int(value)] += 1
    n = len(probes)
    total_categories = len(CATEGORIES)
    single = {
        cat: (counts[cat] + prior_strength) / (n + prior_strength * total_categories)
        for cat in CATEGORIES
    }
    return distribution_from_single(single)


def probe_samples(pattern: str, seed: int, count: int) -> list[int | None]:
    if count == 0:
        return []
    rng = random.Random(SEED_BASE + 700000 + PATTERNS.index(pattern) * 100000 + seed * 31)
    return [sample_delay(pattern, rng) for _ in range(count)]


def predict_distribution(pattern: str, seed: int, policy: str) -> tuple[list[float], int]:
    if policy == "fixed_time":
        return fixed_development_distribution(), 0
    if policy not in PROBE_COUNTS:
        raise ValueError(f"Unknown policy {policy}")
    probes = probe_samples(pattern, seed, PROBE_COUNTS[policy])
    return empirical_distribution(probes), len(probes)


def log_score(probability: float) -> float:
    return -math.log(max(1e-300, probability))


def local_observer_known_checks() -> dict:
    cases = {
        "known_commit_2_5": (2, 5),
        "known_commit_none_3": (None, 3),
        "known_no_commit": (None, None),
    }
    results = {}
    for name, delays in cases.items():
        result = reference_replay(delays)
        results[name] = {
            "delays": list(delays),
            "commit_time": result["commit_time"],
            "no_commit_by_horizon": result["no_commit_by_horizon"],
            "ack_count": len(result["ack_events"]),
            "local_log_entries": len(result["local_log"]),
        }
    return {
        "cases": results,
        "known_commit_passed": results["known_commit_2_5"]["commit_time"] == 2
        and results["known_commit_none_3"]["commit_time"] == 3,
        "known_no_commit_passed": results["known_no_commit"]["commit_time"] is None,
        "local_observations_only": all(
            item["local_log_entries"] == 1 for item in results.values()
        ),
    }
