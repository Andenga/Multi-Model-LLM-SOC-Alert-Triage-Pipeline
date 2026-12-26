# TriageForge Project Log

## Project state

TriageForge is implemented as a local-first research pipeline for SOC alert triage. It includes alert normalization, ATT&CK and asset enrichment, Pydantic output validation, deterministic policy enforcement, embedding retrieval, model benchmarks, injection tests, and run manifests.

## Environment

- Windows 11.
- Intel i7-8650U CPU.
- 15.85 GB RAM.
- CPU-only Ollama inference.
- Development benchmark runtime: Ollama 0.40.22.
- Holdout runtime: Ollama 0.40.23.

## Recorded results

- Historical development benchmark: 152 alerts.
- Historical holdout benchmark: 120 alerts.
- Historical holdout: 20 true positives and 100 false positives.
- Historical Gemma4 holdout recall: 100%.
- Historical Gemma4 holdout missed attacks: 0.
- Historical Gemma4 holdout queue reduction: 0%.
- Revised source-isolated dataset: 92 development alerts and 180 holdout alerts.
- Revised split: 248 false positives and 24 true positives overall.

## Current quality status

- 21 tests pass.
- Ruff passed.
- `pip check` passed.
- Development and holdout alert IDs, groups, and source files do not overlap.
- CI validates the split on Python 3.11 and 3.12.
- Cache JSON uses atomic writes and Pydantic validation.
- Revised split model benchmarks still need to be rerun.
