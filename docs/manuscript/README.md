# Rendering the manuscript

[Read the paper](../../paper/gnn-domain-consensus.pdf) · [Project](../../README.md)

**Distributed consensus under delay: what can a local observer know about agreement?**

Daniel Ari Friedman · Active Inference Institute · ORCID 0000-0001-6232-9096 · daniel@activeinference.institute · Preprint DOI [10.5281/zenodo.25579915](https://doi.org/10.5281/zenodo.25579915).

[Abstract](00_abstract.md) · [Introduction](01_introduction.md) · [Methods](02_methods.md) · [Results](03_results.md) · [Discussion](04_discussion.md) · [Reproducibility](05_reproducibility.md)

Build from a clean revision using the pinned Template checkout at Git tree `30248e8722ff73227b3c090829a57e913ef517f6`:

```sh
export TEMPLATE_ROOT="/absolute/path/to/pinned/template"
export PYTHON=python3.15
sh run.sh check
sh run.sh paper
```
