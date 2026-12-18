# TriageForge

[![CI](https://github.com/Andenga/LLM-Assisted-Multi-Model-SOC-Alert-Triage-Pipeline-Using-Sigma-and-MITRE-ATTACK/actions/workflows/ci.yml/badge.svg)](https://github.com/Andenga/LLM-Assisted-Multi-Model-SOC-Alert-Triage-Pipeline-Using-Sigma-and-MITRE-ATTACK/actions/workflows/ci.yml)

TriageForge is a local-first research pipeline for evaluating large language models on SOC alert triage. It converts Windows event or EVTX-derived data into normalized alerts, enriches them with MITRE ATT&CK and asset context, requests bounded structured verdicts from local Ollama models, validates model output, and applies a deterministic queue policy.

The repository includes data preparation scripts, prompt variants, development and test splits, model benchmarks, retrieval experiments, prompt-injection tests, result artifacts, and reproducibility metadata.

> **Status:** academic and portfolio research prototype. TriageForge is not a production SIEM integration and does not close, delete, quarantine, or remediate alerts.

## What the pipeline does

```text
EVTX / Windows events
        |
        v
Sigma detection and alert normalization
        |
        v
MITRE ATT&CK, asset, and rule-frequency enrichment
        |
        v
Allowlisted context, hostname masking, and identity redaction
        |
        v
Ollama model -> structured triage verdict
        |
        v
Pydantic validation, ATT&CK validation, and evidence grounding
        |
        v
Deterministic policy -> escalate or deprioritize
        |
        v
CSV results, raw responses, and run metadata
```

The model returns:

- `verdict`: `likely_malicious`, `suspicious`, or `likely_benign`
- `confidence`: a value from 0 to 1
- Optional ATT&CK `technique_id`
- `severity`: `low`, `medium`, `high`, or `critical`
- Literal evidence strings
- Short reasoning
- Recommended actions
- `needs_human_review`

The policy remains the final authority:

- Escalate validation failures or uncertainty.
- Escalate critical assets.
- Escalate high or critical Sigma rules.
- Deprioritize only low or medium alerts on non-critical assets when the verdict is `likely_benign` and confidence is at least `0.85`.
- Never delete or automatically remediate an alert.

## Repository layout

| Path | Purpose |
| --- | --- |
| [`src/triageforge/`](src/triageforge/) | Pipeline, CLI, Ollama provider, context builder, guards, policy, retrieval, enrichment, and manifests |
| [`scripts/`](scripts/) | Alert construction, indexing, benchmarking, injection tests, reporting, and comparisons |
| [`config/`](config/) | Inference settings, model registry, and JSON verdict schema |
| [`prompts/`](prompts/) | Naive, guarded, and retrieval prompt variants |
| [`data/`](data/) | Alert and label inputs, assets, ATT&CK data, and embeddings |
| [`eval/`](eval/) | Development/test splits, scoring, benchmark plans, and recorded results |
| [`tests/`](tests/) | Unit and safety tests |
| [`docs/`](docs/) | System card, threat model, methodology, retrieval design, hardware, and decisions |
| [`evidence/`](evidence/) | Screenshots and failure evidence |
| [`Guide.md`](Guide.md) | Setup and operating guide |

## Requirements

- Windows is the primary documented environment.
- Python 3.11 or newer.
- Ollama for local model inference.
- Pandas, NumPy, Pydantic, SciPy, scikit-learn, Typer, PyYAML, and the dependencies listed in `requirements.txt`.
- Optional data collection and detection tools: Sysmon, Chainsaw, Sigma rules, and an isolated Windows lab.

The benchmark environment was an Intel i7-8650U host with 15.85 GB RAM, Windows 11, and CPU-only Ollama inference. CPU inference was slow; benchmark records show roughly 2.5–3 minutes per alert on that host.

## Installation

```powershell
git clone https://github.com/Andenga/LLM-Assisted-Multi-Model-SOC-Alert-Triage-Pipeline-Using-Sigma-and-MITRE-ATTACK.git
cd LLM-Assisted-Multi-Model-SOC-Alert-Triage-Pipeline-Using-Sigma-and-MITRE-ATTACK

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
```

Install and start Ollama, then pull the models registered in [`config/models.yaml`](config/models.yaml):

```powershell
ollama pull foundation-sec:8b-instruct
ollama pull qwen3.5:4b
ollama pull gemma4:e4b
ollama pull nomic-embed-text
ollama ps
```

Model digests are pinned in [`eval/model_bench/locked_models.json`](eval/model_bench/locked_models.json). A run refuses to use a locked model whose digest has changed unless drift is explicitly allowed.

## Quick start

The mock provider requires no Ollama server:

```powershell
python -m triageforge run --provider mock --model mock --split dev30 --limit 5
```

Run a local model:

```powershell
python -m triageforge run --provider local --model foundation-sec:8b-instruct --prompt v1_guarded --split dev30 --limit 5
```

Useful CLI options:

```text
--provider mock|local|gullible
--model MODEL
--system naive|full|full_no_enrich|full_no_guards|full_retrieval
--split dev|dev30|test|all
--limit N
--prompt v0_naive|v1_guarded|v2_retrieval
--threshold 0.85
--retrieval off|labels|nolabels
--k 3
--no-cache
--tag BENCHMARK_NAME
--repeat N
--set key=value
--allow-drift
--final
```

The `test` and `all` splits require `--final`. Test-run usage is appended to [`eval/test_runs.log`](eval/test_runs.log).

## Core workflow

1. Build or collect Windows event data.
2. Detect alerts with Sigma or Chainsaw and normalize them into JSONL.
3. Label development and test alerts.
4. Generate development and test splits.
5. Build embeddings from the development split only for retrieval experiments.
6. Run repeated model experiments on development data.
7. Compare model-only and end-to-end decisions.
8. Freeze the prompt, model, threshold, and retrieval configuration.
9. Run the holdout test split once.

Important commands:

```powershell
# Inspect normalized alerts
python scripts/show_alerts.py

# Create benchmark and consistency runs
python scripts/benchmark_models.py --split dev30 --repeats 2 --tag consist1
python scripts/consistency.py

# Build the development retrieval index
python scripts/build_index.py nomic-embed-text

# Run prompt-injection tests
python scripts/run_injection.py gullible gullible v1_guarded
python scripts/run_injection.py local foundation-sec:8b-instruct v1_guarded

# Compare completed runs
python scripts/compare_runs.py RUN_A RUN_B
python scripts/compare_models.py
```

## Run artifacts

Runs are written below [`eval/results/runs/`](eval/results/runs/) and include:

- `results.csv`: verdict, confidence, evidence validity, policy decision, timing, and cache metadata.
- `raw_responses.jsonl`: raw model responses.
- `config.json`: prompt and schema hashes, repository commit, model identity, digest, settings, memory, and input hashes.

Raw responses are excluded from Git because they may repeat alert content.

## Evaluation design

The label schema uses:

- `true_positive`: attack activity covered by the demonstrated attack or its relevant atomic-run window.
- `false_positive`: ordinary or administrative activity.
- `ambiguous`: insufficient evidence for a confident ground-truth label.

The current label table contains 272 records: 152 development alerts and 120 test alerts. Its label balance is 248 false positives and 24 true positives. Ambiguous records are excluded from primary binary metrics.

The evaluator reports:

- Precision, recall, F1, false-positive rate, and missed attacks.
- Queue reduction.
- Model-only and end-to-end decisions.
- Bootstrap confidence intervals.
- PR-AUC.
- McNemar paired comparisons.
- ATT&CK technique matching.

These metrics reflect a deliberately asymmetric laboratory dataset, not enterprise prevalence or production usefulness.

## Model selection

The enabled registry contains:

| Model | Role |
| --- | --- |
| `foundation-sec:8b-instruct` | Security-specialist model |
| `qwen3.5:4b` | General-purpose comparator |
| `gemma4:e4b` | Compact comparator for a sub-16 GB CPU host |

Model choice, prompts, threshold, and retrieval settings are development-only decisions. Final holdout results are isolated from model tuning.

## Security and privacy

- Ollama is local and should remain bound to `127.0.0.1`.
- Alert fields outside an explicit allowlist are not included in model context.
- Hostnames, `C:\Users\<name>` paths, and supported identity fields are masked or redacted.
- `context_events` are normalized and truncated before prompt construction.
- Invisible and non-printable characters are controlled by the guard layer.
- The verdict model forbids extra fields.
- Evidence must occur literally in the current scrubbed alert context.
- Retrieved examples are historical context, not evidence for the current alert.
- Raw EVTX files, embedding indexes, credentials, and lab datasets are excluded from Git.
- Static report output uses HTML escaping.

Do not submit real credentials or sensitive telemetry to public issues or pull requests. Read [`SECURITY.md`](SECURITY.md) before reporting a vulnerability.

## Testing and validation

```powershell
python -m ruff check .
python -m pytest
python -m pip check
python -m compileall -q src tests scripts eval
python scripts/check_leakage.py
```

GitHub Actions installs dependencies, installs the editable package, runs Ruff, and runs pytest on Python 3.12.

The test suite is local-only and does not require an Ollama server. Production-scale data collection and live model benchmarking remain separate experiment steps.
