# Introduction

Publish a local-view replay that separates an observer’s confidence from protocol guarantees. Keep the protocol unchanged. Forecasting a commit does not certify consensus or replace a formal invariant.

This paper reports **Distributed consensus under delay** in the GNN program's Distributed scheduling track at stage `Extend`. The motivating question is: **What can a local observer know about agreement?** The study tests the comparison "Use a reference protocol simulator for the true commit trace. Compare fixed-time and empirical-latency predictors on commit-time log score and messages per estimate. Hold out delay patterns." in a bounded local design.

**Research questions and contributions.** The pilot builds: - Three-replica leader/follower timing abstraction (quorum 2/3, horizon 12
  ticks, no-commit bin 13). Leader appends at tick 0 and commits at the earliest
  follower ack time; no follower ack within horizon is no-commit.
- Reference replay uses leader-local observations only (own log + received
  acks) and is checked against known commit (`(2,5)→2`, `(None,3)→3`) and
  known no-commit (`(None,None)`).
- Four delay patterns: `fast` development (uniform 1–3), held-out `slow`
  (uniform 4–7), `burst_tail` (80% 1–3, 20% 8–10), `partition` (both followers
  unavailable). 128 worlds per pattern × 4 patterns × 3 predictors = **1,536
  rows**.
- Predictors: `fixed_time` (frozen development-fast distribution, 0 messages),
  `empirical_poll2` (2 latency probes, smoothed empirical distribution, 2
  messages), `empirical_poll4` (4 probes, 4 messages). Score is negative log
  probability of the actual commit-time bin.
- 7 tests, 5 evidence files, deterministic replay manifest. It retains all local evidence and reports limitations and release boundaries explicitly.

## Relation to prior work

The study is anchored in the sources recorded with the proposal @anchor18x1 and follows simulation-study, preregistration, FAIR-data and software-citation practice [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. These sources provide domain context and methodological discipline; they do not validate the synthetic pilot or imply field performance.

## Design at a glance

The study design is summarized in [@fig:design].

| Element | Choice |
|:---|:---|
| Question | What can a local observer know about agreement? |
| Field / program | Distributed systems / Distributed scheduling |
| Mechanism | An observer infers progress and message delay from local terms, acknowledgments and elapsed time. Wait, request a status update or issue a forecast. Prefer calibrated estimates with few messages. |
| Comparison | Use a reference protocol simulator for the true commit trace. Compare fixed-time and empirical-latency predictors on commit-time log score and messages per estimate. Hold out delay patterns. |
| Data | Pinned protocol simulator version, generator for delays and partitions, and an independent committed-index trace with event times. |

The remainder describes the protocol and methods (Section 2), reports the committed results (Section 3), discusses validity boundaries and next tests (Section 4), and records reproduction and claim provenance (Section 5).
