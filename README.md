# Multi-Model LLM SOC Alert Triage Pipeline

**TriageForge** is a local-first, research-oriented SOC alert triage pipeline that compares and combines structured verdicts from multiple LLMs. It normalizes security alerts, adds allowlisted ATT&CK and asset context, validates model output, and applies deterministic escalation policy.

This repository is an academic and portfolio prototype. It is not a production SIEM integration and does not perform autonomous remediation.

## Features

- **Structured model verdicts**: Pydantic models and a JSON schema enforce consistent, extra-property-free output.
- **Allowlisted context**: Only approved alert fields are sent to a model; sensitive identities and paths are scrubbed.
- **Prompt injection defenses**: Untrusted event text is wrapped and normalized, with guarded prompts and an injection test suite.
- **Evidence and policy guards**: Technique IDs and evidence references are checked before a final decision is made.
- **Deterministic policy**: Model verdicts are translated into escalation or deprioritization decisions.
- **Local Ollama inference**: Supports Foundation-Sec, Qwen, and Gemma model configurations without an external LLM API.
- **Development-only retrieval**: Optional Nomic embeddings provide historical alert context with group and label leakage controls.
- **Reproducible runs**: Each run records model identity, configuration, prompt and data hashes, and raw responses.
- **Source-isolated evaluation**: Split checks reject shared alert IDs, groups, and raw source files.
- **Atomic caching**: Cached verdicts use collision-safe run IDs and validated, atomic JSON writes.
- **Benchmark and evaluation tooling**: Repeatability, model comparison, ensembles, confidence intervals, and retrieval ablations.
- **Static HTML reports**: Alert-level reports are generated with escaped model and alert text.

## How It Works

1. Normalize an alert from EVTX/Chainsaw or repository fixtures.
2. Enrich it with the local MITRE ATT&CK catalog, asset metadata, and alert frequency.
3. Build a scrubbed context containing only allowlisted fields.
4. Send the context to a mock provider or a local Ollama model.
5. Parse the response into a schema-constrained verdict.
6. Validate cited techniques and evidence.
7. Apply deterministic escalation policy.
8. Write results and reproducibility metadata.

```text
EVTX / JSON alert
        |
        v
Normalization + enrichment
        |
        v
Sanitized, allowlisted context
        |
        v
Mock, local, or benchmark provider
        |
        v
Validated verdict + deterministic policy
        |
        v
Results, manifests, cache, and report
```

## Project Layout

```text
src/triageforge/       Pipeline implementation and CLI
config/                Model, inference, and JSON schema configuration
data/alerts/           Normalized alert datasets
data/attack/           MITRE ATT&CK STIX data
data/samples/          Small JSONL examples
prompts/               Naive and guarded prompt variants
scripts/               Benchmark, dataset, retrieval, injection, and reporting tools
eval/                  Splits, scoring, ensembles, plans, and test runs
tests/                 Core, safety, pipeline, and smoke tests
docs/                  System card, threat model, methodology, and project documentation
```

## Requirements

- Windows 10 or 11 for the full local lab workflow
- Python 3.11 or newer
- Ollama for live local model inference
- Git
- VMware or another isolated Windows test environment for optional EVTX/Sysmon collection

The mock provider and unit tests do not require Ollama.

## Installation

```powershell
git clone https://github.com/Andenga/Multi-Model-LLM-SOC-Alert-Triage-Pipeline.git
cd Multi-Model-LLM-SOC-Alert-Triage-Pipeline

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
```

Verify the installation:

```powershell
python -c "import triageforge"
python -m pytest
python -m ruff check .
python -m pip check
```

## Quick Start: Mock Pipeline

The mock provider runs without Ollama:

```powershell
python -m triageforge run --provider mock --model mock --split dev30 --limit 5
```

This exercises alert loading, enrichment, context construction, verdict parsing, policy, caching, and run artifact generation.

You can also run the small demonstration script:

```powershell
python scripts/demo.py
```

## Local Ollama Models

Start Ollama locally and keep it bound to `127.0.0.1` or `localhost`. The enabled model registry is in [config/models.yaml](config/models.yaml).

```powershell
ollama --version
ollama pull foundation-sec:8b-instruct
ollama pull qwen3.5:4b
ollama pull gemma4:e4b
ollama pull nomic-embed-text
ollama list
```

Run a local model:

```powershell
python -m triageforge run --provider local --model foundation-sec:8b-instruct --prompt v1_guarded --split dev30 --limit 5
```

Useful CLI options include:

```text
--provider mock | local | gullible
--model MODEL_TAG
--split dev | dev30 | test | all
--limit NUMBER
--prompt v0_naive | v1_guarded | v2_retrieval
--retrieval off | labels | nolabels
--k NUMBER
--no-cache
--tag NAME
--repeat NUMBER
--set key=value
--allow-drift
--final
```

The `test` and `all` splits require `--final`. Develop and tune only against the development split.

## Run Artifacts

Each run creates a directory under `eval/results/runs/` containing:

- `config.json`: run settings, repository commit, model identity, prompt/data hashes, platform details, and Ollama metadata
- `results.csv`: per-alert verdicts and policy decisions
- `raw_responses.jsonl`: model responses and provider statistics

The cache key includes provider, model digest, inference settings, prompt, alert context, retrieval settings, split-isolation implementation, and implementation/guard/policy/schema hashes. Cache files are validated before use and written atomically. Use `--no-cache` for repeatable benchmark runs.

## Evaluation

The repository includes scripts for model comparison, prompt and retrieval experiments, ensembles, consistency checks, and statistical evaluation.

### Recorded Laboratory Results

The benchmark figures below are historical results produced before the source-file isolation update. The current source-isolated split contains 92 development alerts and 180 holdout alerts. The historical models and latency values were not re-benchmarked against this revised split.

The development benchmark contained 152 labeled alerts. The final 120-alert holdout contained 20 true positives and 100 false positives.

| Development model | Missed attacks | Recall | False-positive rate | Evidence failure | Median seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| `gemma4:e4b` | 0 | 100% | 100% | 9.2% | 51.04 |
| `foundation-sec:8b-instruct` | 0 | 100% | 100% | 19.1% | 139.31 |
| `qwen3.5:4b` | 1 | 75% | 77% | 9.9% | 85.67 |

Gemma4 was selected from the recorded benchmark because it missed no development attacks, had the lowest evidence-failure rate among the no-miss candidates, and was the fastest of the three models on CPU.

The recorded Gemma4 holdout result was conservative:

| Holdout metric | Result |
| --- | ---: |
| True positives escalated | 20 / 20 |
| Missed attacks | 0 |
| Recall | 100% |
| False positives escalated | 100 / 100 |
| False-positive rate | 100% |
| Queue reduction | 0% |
| Median alert latency | 73.67 seconds |
| P95 alert latency | 123.97 seconds |

At temperature zero on the repeated development subset, Gemma4 and Foundation-Sec had 100% identical verdict and decision repeats. Qwen 3.5 had 100% identical verdict repeats and 90.5% identical decision repeats.

These are historical laboratory findings on a small, imbalanced, source-overlap-bearing dataset, not enterprise performance estimates. Gemma4's 100% recall did not reduce the holdout queue and is not proof of production safety. The full historical benchmark is documented in [eval/results.md](eval/results.md) and [results.md](results.md).

```powershell
# Compare configured models
python scripts/benchmark_models.py --split dev30 --repeats 2 --tag consist1

# Summarize repeatability
python scripts/consistency.py

# Compare runs or configured models
python scripts/compare_runs.py RUN_A RUN_B
python scripts/compare_models.py

# Evaluate ensemble strategies
python scripts/ensemble_eval.py
```

Run the evaluator directly:

```powershell
python eval/score.py
```

The evaluator calculates precision, recall, F1, false-positive rate, missed attacks, queue reduction, PR-AUC, technique-ID accuracy, and bootstrap or paired comparisons where applicable.

After freezing development configuration, run the holdout explicitly:

```powershell
python -m triageforge run --provider local --model gemma4:e4b --split test --final --no-cache --tag final
```

Do not tune against the test split. The small, imbalanced laboratory dataset should not be interpreted as enterprise prevalence.

## Embedding Retrieval

Build the development-only Nomic embedding index:

```powershell
python scripts/build_index.py nomic-embed-text
```

Retrieval excludes the current alert and its group. Labels can be enabled or disabled by experiment, and retrieved examples are marked as historical context rather than proof.

```powershell
python -m triageforge run --provider local --model gemma4:e4b --split dev30 --retrieval labels --k 3
python -m triageforge run --provider local --model gemma4:e4b --split dev30 --retrieval nolabels --k 3
```

## Prompt-Injection Testing

Run the synthetic injection suite:

```powershell
python scripts/run_injection.py gullible gullible v1_guarded
python scripts/run_injection.py local foundation-sec:8b-instruct v1_guarded
python scripts/run_injection.py local gemma4:e4b v1_guarded
```

The suite is a behavior check, not proof of complete prompt-injection resistance.

## Reporting

Generate an HTML report from a completed run:

```powershell
python scripts/make_report.py RUN_ID
```

The report is written to [docs/report.html](docs/report.html).

## Testing

```powershell
python -m pytest
python -m ruff check .
python -m pip check
python -m compileall -q src tests scripts eval
python scripts/check_leakage.py
```

CI tests Python 3.11 and 3.12 using mock providers and local fixtures, so it does not require Ollama or live external model credentials. CI runs tests, Ruff, compilation, dependency checks, the mock demo, and the leakage checker.

## Documentation

- [Setup and operating guide](Guide.md)
- [Documentation index](docs/README.md)
- [System card](docs/SYSTEM_CARD.md)
- [Threat model](docs/threat_model.md)
- [Methodology](docs/methodology.md)
- [Model selection](docs/model_selection.md)
- [Detection tuning](docs/detection_tuning.md)
- [Embedding retrieval](docs/embedding_retrieval.md)
- [Hardware](docs/hardware.md)
- [Project decisions](docs/decisions.md)
- [Security policy](SECURITY.md)

## Safety and Data Handling

- Keep Ollama and inference results local.
- Do not commit raw EVTX, credentials, live telemetry, raw model responses, embeddings, or sensitive screenshots.
- Prompt context is allowlisted and scrubbed, but attacker-controlled text can still contain sensitive or misleading content.
- Keep test and development alert IDs and groups separated.
- Treat model verdicts as decision support; a human analyst remains responsible for final action.
- Do not use this prototype for autonomous closure or remediation.

## Citation

If you use this project in academic work, cite it through [CITATION.cff](CITATION.cff).
