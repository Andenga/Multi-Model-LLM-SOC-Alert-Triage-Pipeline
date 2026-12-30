# Model and Runtime Update Log

## Ollama runtime

Development benchmark runs: Ollama 0.40.22.

Holdout test run: Ollama 0.40.23.

The model digests remained pinned while the runtime changed. Run manifests and comparison files should treat this as a runtime environment change rather than silently combining it with 0.40.22 results.

## Update procedure

Before changing a model or runtime:

1. Capture the current model inventory.
2. Preserve the existing locked identities.
3. Run a development regression benchmark.
4. Record the new digest and runtime version.
5. Do not merge old and new results into a single model identity.

The inventory and drift tools are:

- [`scripts/inventory_models.py`](../scripts/inventory_models.py)
- [`scripts/drift_check.py`](../scripts/drift_check.py)

## 30 December 2026

The installed runtime is Ollama 0.40.26, newer than the 0.40.22 and 0.40.23 used for earlier benchmarks. The current settings are `format: schema` and `num_predict: 600`.

The runtime and settings used by the 29 December runs are recorded in each run's `config.json`. Check them before comparing those runs with later ones.
