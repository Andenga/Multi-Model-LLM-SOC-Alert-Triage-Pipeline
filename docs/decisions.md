# Project Decisions

## Local Ollama inference

- **Decision:** Use local Ollama models rather than external APIs.
- **Reason:** Preserve a local-first, privacy-oriented research environment.
- **Evidence:** Ollama provider and manifest implementation.

## Deterministic policy backstop

- **Decision:** Do not permit the LLM to reduce the priority of high/critical rules or critical assets.
- **Reason:** Attacker-controlled text and single-event context make model-only verdicts insufficient.
- **Evidence:** [`src/triageforge/policy.py`](../src/triageforge/policy.py) and safety tests.

## Evidence grounding

- **Decision:** Require model evidence to appear literally in the current alert context.
- **Reason:** Detect fabricated or paraphrased evidence.
- **Evidence:** [`src/triageforge/guard.py`](../src/triageforge/guard.py).

## Holdout isolation

- **Decision:** Require `--final` before test-split execution and split by source file.
- **Reason:** Prevent accidental tuning against the final holdout.
- **Evidence:** [`src/triageforge/cli.py`](../src/triageforge/cli.py), [`scripts/split_labels.py`](../scripts/split_labels.py), [`scripts/check_leakage.py`](../scripts/check_leakage.py), and [`eval/test_runs.log`](../eval/test_runs.log).

## Cache integrity

- **Decision:** Include pipeline, prompt, split, retrieval, and data hashes in cache fingerprints; validate and atomically replace cache entries.
- **Reason:** Prevent stale or partial cached model results from contaminating benchmark runs.
- **Evidence:** [`src/triageforge/pipeline.py`](../src/triageforge/pipeline.py).

## Development-only retrieval

- **Decision:** Build retrieval vectors only from development alerts.
- **Reason:** Avoid leakage from holdout ground truth.
- **Evidence:** [`scripts/build_index.py`](../scripts/build_index.py).

## Model lock

- **Decision:** Refuse to merge runs with changed model digests unless drift is explicitly allowed.
- **Reason:** Preserve comparability across model versions.
- **Evidence:** [`src/triageforge/manifest.py`](../src/triageforge/manifest.py) and [`eval/model_bench/locked_models.json`](../eval/model_bench/locked_models.json).

## Abstain verdict

- **Decision:** Allow `insufficient_evidence`, require `missing_information` in the prompt, and always escalate it.
- **Reason:** A model should be able to say it does not know instead of guessing.
- **Evidence:** `prompts/v3_abstain.txt`, `src/triageforge/policy.py` and `tests/test_abstain.py`.
- **Caveat:** Parse failures also produce this verdict, so count them separately.

## Stricter validation

- **Decision:** Require quoted evidence for benign or malicious verdicts, and escalate alerts containing instruction-like text.
- **Reason:** Empty evidence previously passed validation, and injected text could lower an alert's priority.
- **Evidence:** `src/triageforge/guard.py`.

## Neighboring-event context

- **Decision:** Attach nearby events to existing alerts without renumbering them (60-second window, up to 5 events).
- **Reason:** All 311 alerts previously had no context events.
- **Evidence:** `scripts/add_context.py`.

## Schema-constrained output

- **Decision:** Set `format: schema` in `config/inference.yaml`.
- **Reason:** Many replies were rejected by verdict parsing.
- **Evidence:** `config/inference.yaml`. Its effect on parse failures still has to be measured.
