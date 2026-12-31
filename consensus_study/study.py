"""Reproducible exploratory pilot for Study 18 (distributed consensus)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import tempfile
from pathlib import Path
from typing import Any

from .core import (
    DEV_PATTERN,
    HELD_OUT_PATTERNS,
    HORIZON,
    NO_COMMIT_BIN,
    PATTERNS,
    POLICIES,
    PROBE_COUNTS,
    SEED_BASE,
    WORLDS_PER_PATTERN,
    fixed_development_distribution,
    follower_delays,
    local_observer_known_checks,
    log_score,
    outcome_bin,
    predict_distribution,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence"


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_protocol() -> dict[str, Any]:
    return {
        "schema": "consensus-pilot-protocol/v1",
        "study": "GNN Research Study 18: Distributed consensus under delay",
        "date": "2026-12-22",
        "release_boundary": "Local exploratory synthetic three-replica consensus timing pilot only. No remote writes, publication, merge or deposit. No protocol safety or production consensus claim.",
        "reference_protocol": {
            "replicas": 3,
            "quorum": 2,
            "horizon_ticks": HORIZON,
            "no_commit_bin": NO_COMMIT_BIN,
            "commit_rule": "leader appends at tick 0; commits at earliest follower ack time when leader + one follower (quorum 2/3) hold entry; no ack within horizon is no-commit",
            "local_observation_boundary": "leader sees own log and received follower acknowledgments only; reference replay checks known commit and no-commit cases",
            "delay_patterns": {
                "fast": "follower delay uniform {1,2,3}",
                "slow": "follower delay uniform {4,5,6,7}",
                "burst_tail": "80% uniform {1,2,3}, 20% uniform {8,9,10}",
                "partition": "both followers unavailable (no ack within horizon)",
            },
            "development_pattern": DEV_PATTERN,
            "held_out_patterns": list(HELD_OUT_PATTERNS),
            "worlds_per_pattern": WORLDS_PER_PATTERN,
            "seed_base": SEED_BASE,
        },
        "predictors": {
            "fixed_time": "frozen development-fast commit-time distribution; 0 probe messages",
            "empirical_poll2": "2 latency probes from current delay pattern, smoothed empirical delay distribution, min-of-two commit-time convolution; 2 messages",
            "empirical_poll4": "same with 4 probes; 4 messages",
            "probe_prior_strength": 0.5,
            "outcome_bins": [1, HORIZON, NO_COMMIT_BIN],
            "score": f"negative log probability assigned to the sealed protocol outcome (commit tick 1..{HORIZON} or no-commit)",
        },
        "gate_checks": "three-replica reference replay passes known commit and no-commit cases with local observations; all predictor distributions sum to 1; all log scores finite; deterministic replay.",
        "limitations": [
            "Synthetic three-replica leader/follower timing abstraction, not a full Raft or network protocol simulation.",
            "Probes sample network latency independently from the same delay pattern; they do not inspect uncommitted follower state.",
            "Only one leader/entry/quorum at a time; no elections, log divergence, partitions over time or safety proof.",
            f"Four delay patterns with {HORIZON}-step horizon; no real cluster trace.",
        ],
    }


def run_all() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = []
    for pattern in PATTERNS:
        for seed in range(WORLDS_PER_PATTERN):
            delays = follower_delays(pattern, seed)
            actual_bin = outcome_bin(delays)
            for policy in POLICIES:
                distribution, messages = predict_distribution(pattern, seed, policy)
                probability = distribution[actual_bin - 1]
                rows.append(
                    {
                        "pattern": pattern,
                        "split": "development" if pattern == DEV_PATTERN else "held_out",
                        "seed": seed,
                        "delays": list(delays),
                        "actual_outcome_bin": actual_bin,
                        "no_commit": int(actual_bin == NO_COMMIT_BIN),
                        "policy": policy,
                        "predicted_probability_actual": round(probability, 12),
                        "log_score": round(log_score(probability), 9),
                        "messages": messages,
                        "distribution_sum": round(sum(distribution), 12),
                    }
                )
    return rows, local_observer_known_checks()


def summarize(rows: list[dict[str, Any]], reference_checks: dict[str, Any]) -> dict[str, Any]:
    by_pattern = {}
    lookup = {}
    for pattern in PATTERNS:
        pattern_rows = [row for row in rows if row["pattern"] == pattern]
        lookup[pattern] = {}
        policies = {}
        for policy in POLICIES:
            selected = [row for row in pattern_rows if row["policy"] == policy]
            lookup[pattern][policy] = {row["seed"]: row for row in selected}
            policies[policy] = {
                "n": len(selected),
                "mean_log_score": round(statistics.fmean(row["log_score"] for row in selected), 9),
                "mean_messages": round(statistics.fmean(row["messages"] for row in selected), 9),
                "mean_probability_assigned": round(
                    statistics.fmean(row["predicted_probability_actual"] for row in selected), 9
                ),
            }
        pairs = {}
        for left, right in (
            ("empirical_poll2", "fixed_time"),
            ("empirical_poll4", "fixed_time"),
            ("empirical_poll4", "empirical_poll2"),
        ):
            pair = {}
            for metric in ("log_score", "messages"):
                diffs = [
                    lookup[pattern][left][seed][metric] - lookup[pattern][right][seed][metric]
                    for seed in range(WORLDS_PER_PATTERN)
                ]
                pair[metric] = {
                    "mean_difference_left_minus_right": round(statistics.fmean(diffs), 9),
                    "seeds_left_lower": sum(value < -1e-9 for value in diffs),
                    "seeds_left_higher": sum(value > 1e-9 for value in diffs),
                    "seeds_tied": sum(abs(value) <= 1e-9 for value in diffs),
                }
            pairs[f"{left}_minus_{right}"] = pair
        by_pattern[pattern] = {
            "split": "development" if pattern == DEV_PATTERN else "held_out",
            "policies": policies,
            "pairwise": pairs,
        }
    heldout = {}
    for policy in POLICIES:
        selected = [row for row in rows if row["split"] == "held_out" and row["policy"] == policy]
        heldout[policy] = {
            "n": len(selected),
            "mean_log_score": round(statistics.fmean(row["log_score"] for row in selected), 9),
            "mean_messages": round(statistics.fmean(row["messages"] for row in selected), 9),
        }
    max_sum_error = max(abs(row["distribution_sum"] - 1.0) for row in rows)
    reference_local_check_passed = (
        reference_checks["known_commit_passed"]
        and reference_checks["known_no_commit_passed"]
        and reference_checks["local_observations_only"]
    )
    distributions_normalized = max_sum_error < 1e-9
    all_log_scores_finite = all(math.isfinite(row["log_score"]) for row in rows)
    gate = {
        "reference_local_check_passed": reference_local_check_passed,
        "worlds_per_pattern": WORLDS_PER_PATTERN,
        "held_out_patterns": list(HELD_OUT_PATTERNS),
        "rows": len(rows),
        "distributions_normalized": distributions_normalized,
        "max_distribution_sum_error": round(max_sum_error, 12),
        "all_log_scores_finite": all_log_scores_finite,
        "fixed_time_matches_dev_distribution_sum": round(sum(fixed_development_distribution()), 12),
        # The published verdict is the conjunction of the checks above, never a
        # constant: a report must not claim the pilot gate passed on its own.
        "pilot_gate_satisfied": bool(
            reference_local_check_passed and distributions_normalized and all_log_scores_finite
        ),
    }
    return {
        "schema": "consensus-pilot-analysis/v1",
        "unit_of_analysis": "synthetic commit-time world (128 seeds x 4 delay patterns x 3 predictors)",
        "reference_checks": reference_checks,
        "by_pattern": by_pattern,
        "held_out_combined": heldout,
        "gate_checks": gate,
    }


def write_report(path: Path, analysis: dict[str, Any]) -> None:
    gate = analysis["gate_checks"]
    lines = [
        "# Distributed consensus under delay pilot",
        "",
        "Local exploratory synthetic three-replica timing pilot for GNN Research Study 18. No remote write or public release occurred.",
        "",
        "## Gate checks",
        "",
        f"- Reference replay passes known commit/no-commit with local observations: **{gate['reference_local_check_passed']}**.",
        f"- Row count **{gate['rows']}**; distributions normalized (max error {gate['max_distribution_sum_error']:.1e}): **{gate['distributions_normalized']}**; finite log scores: **{gate['all_log_scores_finite']}**.",
        f"- Development pattern **{DEV_PATTERN}**; held-out delay patterns **{', '.join(HELD_OUT_PATTERNS)}**.",
        "",
        "## Commit-time log score and messages per estimate (mean over 128 worlds per pattern)",
        "",
        "| Pattern | Split | Predictor | Mean log score | Mean messages |",
        "|---|---|---|---:|---:|",
    ]
    for pattern in PATTERNS:
        record = analysis["by_pattern"][pattern]
        for policy in POLICIES:
            p = record["policies"][policy]
            lines.append(
                f"| {pattern} | {record['split']} | {policy} | {p['mean_log_score']:.3f} | {p['mean_messages']:.1f} |"
            )
    lines.extend(
        [
            "",
            "## Held-out patterns combined",
            "",
            "| Predictor | Mean log score | Mean messages per estimate |",
            "|---|---:|---:|",
        ]
    )
    for policy in POLICIES:
        p = analysis["held_out_combined"][policy]
        lines.append(f"| {policy} | {p['mean_log_score']:.3f} | {p['mean_messages']:.1f} |")
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            "Synthetic three-replica leader timing abstraction, not a full Raft/network protocol simulation; probes sample independent latency from the same pattern and do not inspect follower state. No safety or production consensus claim follows; protocol safety and truth-oracle consistency are checked only for the frozen replay cases.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=False)
    rows, reference_checks = run_all()
    analysis = summarize(rows, reference_checks)
    write_json(out_dir / "protocol.json", collect_protocol())
    write_json(out_dir / "reference-checks.json", reference_checks)
    write_json(out_dir / "world-results.json", rows)
    write_json(out_dir / "analysis.json", analysis)
    write_report(out_dir / "report.md", analysis)
    manifest_files = {}
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest_files[path.relative_to(out_dir).as_posix()] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
    code_files = {}
    for folder in ("consensus_study", "tests", "tools"):
        for path in sorted((ROOT / folder).glob("*.py")):
            code_files[path.relative_to(ROOT).as_posix()] = sha256_file(path)
    code_files["run.sh"] = sha256_file(ROOT / "run.sh")
    write_json(
        out_dir / "manifest.json",
        {
            "schema": "consensus-manifest/v1",
            "created_by": "consensus_study.study",
            "evidence_files": manifest_files,
            "code_files": code_files,
        },
    )


def verify_existing() -> dict[str, Any]:
    existing = EVIDENCE_DIR
    if not existing.is_dir():
        raise ValueError("Evidence directory missing")
    manifest = json.loads((existing / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["evidence_files"].items():
        if sha256_file(existing / relative) != expected["sha256"]:
            raise ValueError(f"Evidence changed: {relative}")
    for relative, expected in manifest["code_files"].items():
        if sha256_file(ROOT / relative) != expected:
            raise ValueError(f"Code changed: {relative}")
    with tempfile.TemporaryDirectory(prefix="consensus-replay-") as folder:
        replay = Path(folder) / "evidence"
        generate_all(replay)
        for relative in ("protocol.json", "reference-checks.json", "world-results.json", "analysis.json", "report.md"):
            if (existing / relative).read_bytes() != (replay / relative).read_bytes():
                raise ValueError(f"Replay mismatch: {relative}")
    return {"ok": True, "evidence_files_checked": len(manifest["evidence_files"]), "replayed_files": 5, "manifest_sha256": sha256_file(existing / "manifest.json")}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--out", type=Path, default=EVIDENCE_DIR)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.command == "run":
        target = args.out.resolve()
        if target.exists():
            raise SystemExit(f"Refusing to overwrite {target}")
        generate_all(target)
        print(f"Wrote evidence to {target}")
    else:
        print(json.dumps(verify_existing(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
