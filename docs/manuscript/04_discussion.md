# Discussion

## What the evidence supports

- **Gate passes:** reference local check passes; all predictor distributions
  sum to 1 (max error 0.0); all log scores finite; development `fast`, held-out
  patterns `slow, burst_tail, partition`.
- **Held-out combined mean log score (lower is better):** `fixed_time`
  **14.155** (0 msgs), `empirical_poll2` **2.069** (2 msgs), `empirical_poll4`
  **1.713** (4 msgs).
- **Per-pattern nuance:** fixed-time is adequate on fast development (.900) and
  burst_tail (1.018, slightly better than poll4 1.686), but fails on slow
  (20.723) and partition (20.723). Empirical polling adapts: poll4 reaches 1.759
  slow / 1.695 partition; poll2 1.956 / 2.448. Extra probes help most when
  outcomes are rare or out-of-development (partition), less when the frozen
  prior already matches.
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

The comparison is bounded by the recorded gate and release boundary: Publish a local-view replay that separates an observer’s confidence from protocol guarantees. Keep the protocol unchanged. Forecasting a commit does not certify consensus or replace a formal invariant.

## Relation to prior work and program context

The anchors recorded for this study @anchor18x1 provide the domain framing; methodological and provenance practice follows [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. The pilot does not claim empirical or field validation beyond its synthetic or constructed fixtures.

## Threats to validity and limitations

Synthetic three-replica leader timing abstraction, not a full Raft/network
protocol simulation; probes sample independent latency from the same pattern
and do not inspect follower state. No safety or production consensus claim
follows; protocol safety and truth-oracle consistency are checked only for the
frozen replay cases. No real cluster trace was used. See
docs/review.md (`docs/review.md`).

## Implications and next tests

The study's scale path is: Start with a three-replica simulated log, then add changing workloads and heterogeneous links. Extend the existing stack’s failover statistics into a model of sequential belief and observation. Next tests should preserve the committed gate, separate synthetic fixtures from empirical data, and evaluate acquisition, inference or policy alternatives under matched budgets.

## Conclusion

Distributed consensus under delay is a verified, reproducible local study. Its headline results, gate checks and limitations are recorded in the committed evidence and summarized in the results; empirical and deployment claims remain outside this pilot unless independently validated.
