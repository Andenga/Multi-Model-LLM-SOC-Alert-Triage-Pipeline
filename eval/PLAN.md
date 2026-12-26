# TriageForge Holdout Evaluation Plan

## Frozen holdout

This is the historical frozen holdout plan and benchmark. It predates source-file-isolated splitting and must not be compared directly with the revised split without rerunning models.

- Dataset: `data/alerts/all_alerts.jsonl`
- Labels: `data/labels.csv`
- Holdout: 180 source-isolated test alerts
- Development: 92 source-isolated alerts
- Ambiguous alerts: excluded from binary metrics
- Policy threshold: 0.85
- Retrieval: excluded from headline holdout runs

## Frozen models

- `gemma4:e4b`
- `foundation-sec:8b-instruct`
- `qwen3.5:4b`

Exact identities are in `eval/model_bench/locked_models.json`.

## Holdout metrics

- Missed attacks.
- Recall.
- Precision.
- False-positive rate.
- Queue reduction.
- Parse-failure rate.
- Evidence-validity rate.
- Median and p95 latency.
- Precision adjusted to a 1% prevalence scenario.

The primary safety result is missed attacks. Ambiguous records remain outside primary binary scoring.

## Holdout discipline

Development data is used for model and prompt selection. Test data requires `--final` and should not be used to tune configuration or labels.

The result recorded for the Gemma4 holdout is:

- 20/20 true attacks escalated.
- 100 false positives escalated.
- 0% queue reduction.
- 73.67-second median alert latency.
