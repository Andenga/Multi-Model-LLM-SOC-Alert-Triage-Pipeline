# TriageForge Model Evaluation Plan

## Candidates

The enabled candidates are:

- `gemma4:e4b`: compact comparator.
- `foundation-sec:8b-instruct`: security-specialist comparator.
- `qwen3.5:4b`: general-purpose comparator.

The exact digests are locked in `eval/model_bench/locked_models.json`.

## Development protocol

- Rerun model comparisons after source-file-isolated splitting.

- Run full development comparison one pass per model.
- Run repeated temperature-zero tests on `eval/dev30.csv`.
- Use cached runs for exploratory work and uncached runs for benchmark evidence.
- Record Ollama version, digest, prompt, schema, settings, memory, and timing.

## Winner criteria

1. Reject any configuration violating critical-asset or high/critical-rule escalation invariants.
2. Prefer zero missed attacks.
3. Compare false-positive rate and precision.
4. Compare evidence validity and parse reliability.
5. Compare ATT&CK technique matching.
6. Compare CPU latency, memory use, and repeatability.

F1 and PR-AUC are supporting metrics.

## Recorded development result

Gemma4 achieved zero missed attacks, 100% repeatability on the repeated subset, and the fastest recorded median development latency among the three candidates.

It also escalated all recorded development alerts and therefore provided no queue reduction.
