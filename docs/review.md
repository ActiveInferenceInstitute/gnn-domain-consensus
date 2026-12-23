# Protocol, review and gate disposition

- **Question:** How does network delay uncertainty change commit-time
  prediction and the value of probing?
- **Pinned synthetic protocol:** 3 replicas (leader + 2 followers), quorum 2,
  horizon 12, append at tick 0, commit at earliest follower ack; 128 worlds per
  pattern × 4 patterns (`fast` dev, held-out `slow`, `burst_tail`, `partition`)
  × 3 predictors = 1,536 rows. Predictors: frozen dev distribution (0 probes),
  empirical smoothed distribution with 2 or 4 probes (prior strength 0.5).
- **Gate satisfied locally:** reference replay passes known commit and
  no-commit cases using local observations only; distributions normalized;
  finite log scores; deterministic replay.
- **Findings:** held-out combined mean log score fixed_time 14.155 vs
  empirical_poll2 2.069 vs empirical_poll4 1.713. Fixed-time fails on slow and
  partition (20.723) while remaining best on burst_tail (1.018 vs 1.686), showing
  that a well-matched frozen prior can beat polling and that aggressive delay
  shifts break it.
- **Out of scope:** real Raft/network trace, elections, log divergence, partitions
  over time, correlated probe latency, safety/liveness proof, burst-aware or
  adaptive probe policies.
- **Boundary:** synthetic protocol only; no remote/public/archive action; prior
  receipts preserved.
