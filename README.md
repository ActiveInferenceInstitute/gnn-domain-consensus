# Distributed consensus under delay: what can a local observer know about agreement?

[Read the paper](paper/gnn-domain-consensus.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Source release v2026.12.23.1](https://github.com/ActiveInferenceInstitute/gnn-domain-consensus/tree/v2026.12.23.1)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25581604](https://doi.org/10.5281/zenodo.25581604) · [Concept DOI 10.5281/zenodo.25579914](https://doi.org/10.5281/zenodo.25579914) · [Zenodo record 25581604](https://zenodo.org/records/25581604) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.distributed-consensus-delay-local-observer) · [Source release v2026.12.23.1](https://github.com/ActiveInferenceInstitute/gnn-domain-consensus/releases/tag/v2026.12.23.1) · [Offline HTML](paper/gnn-domain-consensus.html) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-consensus/tree/main)

**Status: published research preprint; DOI [10.5281/zenodo.25581604](https://doi.org/10.5281/zenodo.25581604) · Source release [v2026.12.23.1](https://github.com/ActiveInferenceInstitute/gnn-domain-consensus/tree/v2026.12.23.1).** Publication-ready manuscript for Distributed consensus under delay in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

## Question

What can a local observer know about agreement?

## Findings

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

## Reproduce

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh evidence
PYTHON=python3.15 sh run.sh paper   # requires TEMPLATE_ROOT pinned Template checkout
```

`sh run.sh check` runs the pilot tests plus publication checks. `sh run.sh evidence` verifies the committed evidence manifest and source hashes. The tracked artifacts are `paper/gnn-domain-consensus.pdf`, `paper/gnn-domain-consensus.html` and `paper/receipt.json`.

## Scope and boundary

Publish a local-view replay that separates an observer’s confidence from protocol guarantees. Keep the protocol unchanged. Forecasting a commit does not certify consensus or replace a formal invariant.

See `docs/review.md` and `docs/claims.md` for limitations and claim provenance. Data and software provenance follow citation and FAIR-data practice.
