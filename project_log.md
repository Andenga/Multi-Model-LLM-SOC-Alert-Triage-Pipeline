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

- Development: 152 alerts.
- Holdout: 120 alerts.
- 20 holdout true positives.
- 100 holdout false positives.
- Gemma4 holdout recall: 100%.
- Gemma4 holdout missed attacks: 0.
- Gemma4 holdout queue reduction: 0%.

## Current quality status

- 16 tests passed after the documented dependency installation.
- Ruff passed.
- `pip check` passed.
- Development and holdout alert IDs do not overlap.
- Development and holdout groups do not overlap.
- Source-file overlap remains present and should be considered during interpretation.
