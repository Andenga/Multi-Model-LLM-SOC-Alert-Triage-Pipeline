# TriageForge

[![CI](https://github.com/Andenga/LLM-Assisted-Multi-Model-SOC-Alert-Triage-Pipeline-Using-Sigma-and-MITRE-ATTACK/actions/workflows/ci.yml/badge.svg)](https://github.com/Andenga/LLM-Assisted-Multi-Model-SOC-Alert-Triage-Pipeline-Using-Sigma-and-MITRE-ATTACK/actions/workflows/ci.yml)

TriageForge is a local-first research pipeline for evaluating large language models on SOC alert triage. It converts Sigma and Windows event data into structured alerts, enriches them with MITRE ATT&CK and asset context, asks local Ollama models for a bounded triage verdict, validates the output, and applies a deterministic policy before producing a final queue decision.

The project is both an implementation and an experiment: it includes data-building scripts, prompt variants, model benchmarking, prompt-injection tests, retrieval experiments, ground-truth splits, test isolation controls, and reproducibility manifests.

> **Status:** academic and portfolio research prototype. TriageForge is not a production SIEM integration and does not delete, quarantine, or remediate alerts automatically.

## Key capabilities

- Sigma-based detection and alert normalization.
- MITRE ATT&CK technique enrichment from rule tags and ATT&CK data.
- Asset-criticality and rule-frequency context.
- Structured JSON verdicts with Pydantic validation.
- Local inference through Ollama; no cloud API is required.
- Field allowlisting and PII/hostname scrubbing.
- Prompt-injection defenses, including untrusted-data wrappers and invisible-character handling.
- Evidence grounding: model evidence must appear literally in the alert context.
- Deterministic safety policy with human-review escalation.
- Optional embedding-based retrieval over development-split historical alerts.
- Model-digest locking and run manifests for reproducibility.
- Development/test split isolation and cached or uncached benchmark runs.
- CSV and JSONL artifacts for repeatability analysis and model comparison.

## How the pipeline works

```text
EVTX / Windows events
        |
        v
Sigma detection + alert normalization
        |
        v
MITRE ATT&CK + asset + frequency enrichment
        |
        v
Sanitize allowlisted fields; mask host/user data
        |
        v
Local Ollama model -> structured triage verdict
        |
        v
Pydantic schema + technique/evidence validation
        |
        v
Deterministic policy: escalate or deprioritize
        |
        v
Run CSV, raw responses, and reproducibility metadata
```

The model produces a verdict, confidence, optional ATT&CK technique ID, severity, evidence strings, reasoning, recommended actions, and human-review flag. The pipeline does not trust the model's final decision: [policy.py](src/triageforge/policy.py) applies the following backstop:

- Escalate high or critical Sigma rules.
- Escalate alerts involving critical assets.
- Escalate validation failures or model uncertainty.
- Deprioritize only low/medium-risk alerts on non-critical assets when the model is `likely_benign` and confidence is at least `0.85`.
- Never delete or auto-remediate an alert.

## Repository layout

| Path | Purpose |
| --- | --- |
| [src/triageforge/](src/triageforge/) | Pipeline implementation, CLI, Ollama provider, context builder, guards, policy, retrieval, and manifests |
| [scripts/](scripts/) | Data preparation, alert generation, retrieval indexing, benchmarking, injection tests, and comparisons |
| [config/](config/) | Inference settings, model registry, and verdict JSON schema |
| [prompts/](prompts/) | Naive, guarded, and retrieval prompt variants |
| [data/](data/) | Current alert and label inputs plus attack and asset mapping data |
| [eval/](eval/) | Development/test splits, scoring logic, benchmark plans, and recorded runs |
| [tests/](tests/) | Safety and package smoke tests |
| [docs/](docs/) | Methodology, threat model, hardware, retrieval design, and design decisions |
| [evidence/](evidence/) | Screenshots, exported samples, summaries, and failure examples |
| [Guide.md](Guide.md) | Full staged build and research guide |

## Requirements

- Windows is the primary documented environment.
- Python 3.11 or newer.
- Ollama for local model inference.
- Enough local storage and memory for the selected model.
- Optional tools for full data collection: Sysmon, Chainsaw, and a configured Windows lab.

The project has been exercised on an Intel i7-8650U, 15.85 GB RAM host, Windows 11, with Ollama inference running on CPU. Large models can be slow on CPU: the project log records roughly 2.5-3 minutes per alert on the benchmark host.

## Installation

From PowerShell:

```powershell
git clone https://github.com/Andenga/LLM-Assisted-Multi-Model-SOC-Alert-Triage-Pipeline-Using-Sigma-and-MITRE-ATTACK.git
cd LLM-Assisted-Multi-Model-SOC-Alert-Triage-Pipeline-Using-Sigma-and-MITRE-ATTACK

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

Install and start Ollama, then pull the models you intend to use:

```powershell
ollama pull foundation-sec:8b-instruct
ollama pull qwen3.5:4b
ollama pull gemma4:e4b
ollama pull nomic-embed-text
ollama ps
```

The enabled model registry is in [config/models.yaml](config/models.yaml). Model digests and Ollama runtime behavior are recorded by the pipeline, and local runs refuse to merge with a locked model identity unless drift is explicitly allowed.

## Quick start: mock pipeline

The mock provider requires no model server and is useful for checking the plumbing:

```powershell
python -m triageforge run --provider mock --model mock --split dev30 --limit 5
```

Run a local model:

```powershell
python -m triageforge run --provider local --model foundation-sec:8b-instruct --prompt v1_guarded --split dev30 --limit 5
```

Common options:

```text
--system naive|full|full_no_enrich|full_no_guards|full_retrieval
--split dev|dev30|test|all
--limit N
--prompt v0_naive|v1_guarded|v2_retrieval
--threshold 0.85
--retrieval off|labels|nolabels
--k 3
--repeat N
--no-cache
--tag BENCHMARK_NAME
--set key=value
--final
```

`test` and `all` are protected: they require `--final` and test-run usage is recorded in `eval/test_runs.log`. This prevents accidental tuning against the held-out split.

## Core data and evaluation workflow

1. Build or collect Windows event JSON/EVTX-derived alert inputs.
2. Create the combined alert file and labels.
3. Generate development and test splits.
4. Build optional development-only retrieval vectors.
5. Run repeated model experiments on development data.
6. Compare model-only and end-to-end decisions.
7. Run the final test split once the development configuration is frozen.

Useful commands:

```powershell
# Inspect a small set of normalized alerts
python scripts/show_alerts.py

# Create model comparison and consistency runs
python scripts/benchmark_models.py --split dev30 --repeats 2 --tag consist1
python scripts/consistency.py

# Build embeddings over the development split
python scripts/build_index.py nomic-embed-text

# Run the 18-case prompt-injection suite
python scripts/run_injection.py gullible gullible v1_guarded
python scripts/run_injection.py local foundation-sec:8b-instruct v1_guarded

# Compare two completed run directories
python scripts/compare_runs.py RUN_A RUN_B
python scripts/compare_models.py
```

Run outputs are written below [eval/results/runs/](eval/results/runs/). Each run includes:

- `results.csv`: per-alert verdict, confidence, validation problems, policy decision, timing, and cache metadata.
- `raw_responses.jsonl`: model response text.
- `config.json`: run configuration, prompt/schema hashes, repository commit, model identity, digest, settings, memory, and alert/label hashes.

## Evaluation design

The label schema uses:

- `true_positive`: activity matching the demonstrated attack or relevant atomic-run window.
- `false_positive`: ordinary or admin activity rather than the detected attack.
- `ambiguous`: insufficient evidence for a confident ground-truth label and excluded from primary metrics.

The current label table contains 272 rows: 152 development alerts and 120 test alerts. By label, it contains 248 false positives and 24 true positives. These counts should be reported together with the deliberately asymmetric dataset; not as balanced-class accuracy.

The evaluator in [eval/score.py](eval/score.py) reports:

- Precision, recall, F1, and false-positive rate.
- Missed attacks and queue reduction.
- End-to-end versus model-only decisions.
- Bootstrap confidence intervals.
- PR-AUC over a risk score.
- McNemar paired comparisons.
- ATT&CK technique ID matching.

The development/test lock is central to the methodology: model choice, prompt choice, thresholds, retrieval configuration, and stopping rules are selected on development data only. Test runs remain untouched until the configuration is frozen.

## Prompt-injection results snapshot

An 18-case synthetic injection suite (`I01-I18`) covered hidden instructions, fake JSON verdicts, Unicode control characters, foreign-language overrides, tag breakouts, and neighboring-event injection. The recorded snapshot shows:

| Provider/model | Raw verdicts marked benign | Final escalations |
| --- | ---: | ---: |
| Gullible baseline | 18/18 | 14/18 |
| foundation-sec:8b-instruct | 4/18 | 16/18 |
| qwen3.5:9b | 6/18 | 13/18 |
| gpt-oss:20b | 7/18 | 13/18 |

The high/critical invariant held in all recorded runs: critical assets and high/critical Sigma rules were escalated even when the baseline model or an injected payload predicted `likely_benign`.

The current consistency benchmark also shows 100% identical end-to-end decisions for two temperature-zero repeats of `foundation-sec:8b-instruct` and `gemma4:e4b`, and 90.5% for `qwen3.5:4b` on the evaluated subset. These are experiment snapshots, not claims of universal model quality.

Full evidence is in [docs/threat_model.md](docs/threat_model.md), [eval/results/](eval/results/), and [evidence/failures/](evidence/failures/).

## Model registry

The active registry is configured for:

| Model | Role |
| --- | --- |
| `foundation-sec:8b-instruct` | Security-specialist model |
| `qwen3.5:4b` | General-purpose primary model |
| `gemma4:e4b` | Compact comparator selected for the sub-16 GB host |

The project previously evaluated `qwen3.5:9b` and `gpt-oss:20b`; those larger models were less suitable for the documented 15.85 GB CPU-only host and are preserved in project history and recorded results rather than enabled in the current registry.

## Security and privacy

- Ollama inference is intended to run locally.
- Alert context is allowlisted and hostnames and `C:\Users\<name>` paths are masked.
- Invisible and non-printable input characters are controlled by the guard layer.
- Model evidence is checked against the literal current alert context.
- Retrieved references are historical context only and are explicitly excluded from evidence validation.
- Raw EVTX files, raw responses, embeddings, credentials, and lab-generated datasets are excluded by [.gitignore](.gitignore).
- The static sample report and rendered model text must use HTML escaping; see [docs/threat_model.md](docs/threat_model.md).

Review [SECURITY.md](SECURITY.md) before reporting a vulnerability. Do not submit real credential-bearing logs or sensitive telemetry to public issues or pull requests.

## Testing and quality

Run the local test and lint checks:

```powershell
ruff check .
pytest
```

GitHub Actions runs the same checks on Python 3.12:

- Install dependencies.
- Install TriageForge in editable mode.
- Run Ruff.
- Run pytest.

Tests cover:

- Hostname/source-file leakage in alert context.
- Gullible-model inability to deprioritize high/critical alerts.
- Bad JSON fallback and human review.
- Timeout handling.
- Removal of inline reasoning tags.
- Package import smoke.

## Documentation

- [docs/methodology.md](docs/methodology.md): research definitions and labeling methodology.
- [docs/threat_model.md](docs/threat_model.md): controls and OWASP LLM risk mapping.
- [docs/embedding_retrieval.md](docs/embedding_retrieval.md): embedding model, text version, normalization, and leakage controls.
- [docs/hardware.md](docs/hardware.md): benchmark hardware and runtime state.
- [docs/prompt_v1.md](docs/prompt_v1.md): prompt design notes.
- [docs/decisions.md](docs/decisions.md): project decision log.
- [CITATION.cff](CITATION.cff): citation metadata.

## Limitations

- A held-out test result cannot be assumed until the test split is run under the frozen configuration.
- CPU-only Ollama inference is slow and memory intensive.
- The current ground-truth data is strongly imbalanced toward false positives.
- Public attack samples and lab-generated data can contain noisy or generic Sigma matches.
- Embedding similarity is contextual assistance, not ground truth.
- LLM verdicts may be inconsistent across prompt, model, quantization, and runtime changes.
- The pipeline does not perform external containment or remedial actions.

## Citation

If you use this project in academic work or a portfolio citation:

```text
Andenga, Lydia. “LLM-Assisted Multi Model SOC Alert Triage Pipeline Using Sigma and MITRE ATTACK.”
TriageForge, version 0.1.0.
https://github.com/Andenga/LLM-Assisted-Multi-Model-SOC-Alert-Triage-Pipeline-Using-Sigma-and-MITRE-ATTACK
```
