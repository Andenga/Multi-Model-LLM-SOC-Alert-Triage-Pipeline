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

- 25 tests pass (30 December 2026).
- Ruff passed.
- `pip check` passed.
- Development and holdout alert IDs, groups, and source files do not overlap.
- CI validates the split on Python 3.11 and 3.12.
- Cache JSON uses atomic writes and Pydantic validation.
- Revised split model benchmarks still need to be rerun.

## 29 December 2026

- Added neighboring events to all 311 alerts.
- Rebuilt the retrieval index from development alerts, after finding test alerts in the old one.
- Fixed embedding model name matching in `manifest.py`.
- Added the `insufficient_evidence` verdict, evidence requirement and injection pattern check.
- Fixed an `UnboundLocalError` in `guard.py` caused by using `haystack` before assigning it.
- Ran all three models on the 92 development alerts and the injection suite.
- Found that almost all abstentions were parse failures.

### Open

- Fix parse failures and rerun.
- Decide the labelling rule for test-harness activity.
- Collect more true attacks before running the test split.

## 30 December 2026

- `python -m pytest`: 25 passed (Python 3.14.6).
- Current settings: Ollama 0.40.26, `format: schema`, `num_predict: 600`.
