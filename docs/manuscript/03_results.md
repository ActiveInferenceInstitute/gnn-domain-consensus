# Results

Primary evidence is shown in [@fig:results], secondary comparison in [@fig:sensitivity] and gate verification in [@fig:checks].

Local exploratory synthetic three-replica timing pilot for GNN Research Study 18. No remote write or public release occurred.

## Gate checks

- Reference replay passes known commit/no-commit with local observations: **True**.
- Row count **1536**; distributions normalized (max error 0.0e+00): **True**; finite log scores: **True**.
- Development pattern **fast**; held-out delay patterns **slow, burst_tail, partition**.

## Commit-time log score and messages per estimate (mean over 128 worlds per pattern)

| Pattern | Split | Predictor | Mean log score | Mean messages |
|---|---|---|---:|---:|
| fast | development | fixed_time | 0.900 | 0.0 |
| fast | development | empirical_poll2 | 1.575 | 2.0 |
| fast | development | empirical_poll4 | 1.336 | 4.0 |
| slow | held_out | fixed_time | 20.723 | 0.0 |
| slow | held_out | empirical_poll2 | 1.956 | 2.0 |
| slow | held_out | empirical_poll4 | 1.759 | 4.0 |
| burst_tail | held_out | fixed_time | 1.018 | 0.0 |
| burst_tail | held_out | empirical_poll2 | 1.803 | 2.0 |
| burst_tail | held_out | empirical_poll4 | 1.686 | 4.0 |
| partition | held_out | fixed_time | 20.723 | 0.0 |
| partition | held_out | empirical_poll2 | 2.448 | 2.0 |
| partition | held_out | empirical_poll4 | 1.695 | 4.0 |

## Held-out patterns combined

| Predictor | Mean log score | Mean messages per estimate |
|---|---:|---:|
| fixed_time | 14.155 | 0.0 |
| empirical_poll2 | 2.069 | 2.0 |
| empirical_poll4 | 1.713 | 4.0 |

## Interpretation boundary

Synthetic three-replica leader timing abstraction, not a full Raft/network protocol simulation; probes sample independent latency from the same pattern and do not inspect follower state. No safety or production consensus claim follows; protocol safety and truth-oracle consistency are checked only for the frozen replay cases.
