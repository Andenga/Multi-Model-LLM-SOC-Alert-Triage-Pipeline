# TriageForge Setup and Operating Guide

This guide describes the current TriageForge repository. It covers setup, local execution, alert creation, evaluation, retrieval, prompt-injection testing, and reporting.

TriageForge is an academic and portfolio research prototype. It is not a production SIEM integration and does not perform autonomous remediation.

## 1. Prerequisites

Use Windows 10 or 11 for the full lab workflow. The Python package also has no Windows-only hard requirement for mock and unit-test execution.

Required for local inference:

- Python 3.11 or newer
- Git
- Ollama
- Enough RAM and disk space for the selected models
- A browser or terminal for Ollama administration

Optional for end-to-end event processing:

- VMware or another isolated Windows test environment
- Sysmon
- Chainsaw
- Sigma rules
- MITRE ATT&CK STIX data
- Atomic Red Team or similar lab-generated attack activity

The benchmark project was exercised on an Intel i7-8650U, 15.85 GB RAM, Windows 11 host using CPU-only inference.

## 2. Clone and install

```powershell
git clone https://github.com/Andenga/Multi-Model-LLM-SOC-Alert-Triage-Pipeline.git
cd Multi-Model-LLM-SOC-Alert-Triage-Pipeline

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
```

Verify the package and test tools:

```powershell
python -c "import triageforge"
python -m pytest
python -m ruff check .
python -m pip check
python -m compileall -q src tests scripts eval
python scripts/check_leakage.py
python scripts/demo.py
```

## 3. Install and configure Ollama

Download Ollama, start its service, and confirm it is reachable only locally.

```powershell
ollama --version
ollama ps
```

Keep Ollama bound to `127.0.0.1` or `localhost`. Do not expose its API to an untrusted network.

Pull the enabled models:

```powershell
ollama pull foundation-sec:8b-instruct
ollama pull qwen3.5:4b
ollama pull gemma4:e4b
ollama pull nomic-embed-text
ollama list
```

The registry is maintained in [`config/models.yaml`](config/models.yaml). Inference defaults are in [`config/inference.yaml`](config/inference.yaml).

Model identities and digests are recorded in [`eval/model_bench/locked_models.json`](eval/model_bench/locked_models.json). The pipeline refuses to merge a run with a changed locked model digest unless `--allow-drift` is supplied.

## 4. Pipeline architecture

The implementation is organized as follows:

- [`src/triageforge/detect.py`](src/triageforge/detect.py): Chainsaw and EVTX alert normalization.
- [`src/triageforge/models.py`](src/triageforge/models.py): Pydantic alert and verdict models.
- [`src/triageforge/context.py`](src/triageforge/context.py): Allowlisted and sanitized model context.
- [`src/triageforge/enrich.py`](src/triageforge/enrich.py): ATT&CK, asset, and frequency enrichment.
- [`src/triageforge/guard.py`](src/triageforge/guard.py): Technique and evidence validation.
- [`src/triageforge/policy.py`](src/triageforge/policy.py): Final escalation and deprioritization policy.
- [`src/triageforge/retrieval.py`](src/triageforge/retrieval.py): Development-only embedding retrieval.
- [`src/triageforge/triage.py`](src/triageforge/triage.py): Provider dispatch and JSON parsing.
- [`src/triageforge/pipeline.py`](src/triageforge/pipeline.py): Run orchestration and run artifacts.
- [`src/triageforge/manifest.py`](src/triageforge/manifest.py): Model and Ollama identity checks.

The normal flow is:

1. Normalize an alert.
2. Enrich it from the local ATT&CK catalog and asset map.
3. Build an allowlisted, scrubbed context.
4. Ask Ollama for a structured verdict.
5. Parse and validate the verdict.
6. Apply the deterministic policy.
7. Write results and reproducibility metadata.

## 5. Context and privacy controls

The context builder includes only fields in `ALLOWED`:

- `Image`
- `CommandLine`
- `ParentImage`
- `ParentCommandLine`
- `User`
- `TargetFilename`
- `TargetObject`
- `DestinationIp`
- `DestinationPort`
- `ScriptBlockText`
- `NewProcessName`
- `SubjectUserName`

The context builder does not fall back to arbitrary alert fields. Disallowed fields are omitted.

Supported identity fields are replaced with `USER`. Hostnames are replaced with `HOST`, and `C:\Users\<name>` paths are normalized to `C:\Users\USER`.

Alert fields, neighbor events, and rule text remain potentially attacker-controlled. Neighbor text is sanitized, normalized, limited to 300 characters per event, and wrapped as untrusted data in prompts.
Rule titles and tags are also sanitized and length-limited before prompt insertion.

The verdict model has `extra='forbid'`, and [`config/json_schema_v1.json`](config/json_schema_v1.json) rejects extra properties.

## 6. Build the alert dataset

The repository expects normalized alerts in [`data/alerts/all_alerts.jsonl`](data/alerts/all_alerts.jsonl). Useful scripts include:

```powershell
python scripts/show_alerts.py
python scripts/build_alert_set.py
python scripts/make_labels.py
python scripts/split_labels.py
python scripts/check_leakage.py
```

Every alert includes an alert ID, timestamp, host, rule metadata, tags, fields, source file, origin, and optional neighboring events.

For lab activity, preserve the timing and cleanup boundaries needed to distinguish:

- True positives in a demonstrated attack window.
- False positives outside the relevant attack window.
- Ambiguous activity that cannot be confidently classified.

Labels are stored in [`data/labels.csv`](data/labels.csv). After source-file-isolated splitting, the current label table contains 272 records: 92 development alerts and 180 test alerts, including 248 false positives and 24 true positives. The split removes shared alert IDs, groups, and source files.

## 7. Run a mock pipeline

No model server is needed for the mock provider:

```powershell
python -m triageforge run --provider mock --model mock --split dev30 --limit 5
```

The mock provider is useful for confirming:

- Package installation.
- Alert loading.
- Context construction.
- Pydantic parsing.
- Policy behavior.
- Run artifact generation.

## 8. Run a local model

```powershell
python -m triageforge run --provider local --model foundation-sec:8b-instruct --prompt v1_guarded --split dev30 --limit 5
```

Main CLI options:

```text
--provider       mock, local, or gullible
--model          Ollama model tag or mock model name
--system         naive, full, full_no_enrich, full_no_guards, or full_retrieval
--split          dev, dev30, test, or all
--limit          Maximum number of alerts
--prompt         v0_naive, v1_guarded, or v2_retrieval
--threshold      Benign deprioritization threshold
--retrieval      off, labels, or nolabels
--k              Number of retrieved references
--no-cache       Ignore and bypass cached model responses
--tag            Benchmark experiment name
--repeat         Repeat number recorded in the run
--set           key=value inference override; repeatable
--allow-drift    Permit running against a changed model digest
--final          Permit access to test or all
```

The test and all splits require `--final`. Test run IDs are appended to [`eval/test_runs.log`](eval/test_runs.log).

## 9. Run manifests and caching

Every run creates a directory below [`eval/results/runs/`](eval/results/runs/) containing:

- `results.csv`
- `raw_responses.jsonl`
- `config.json`

`config.json` records:

- Run settings.
- Repository commit.
- Model name and digest.
- Quantization and memory data.
- Ollama version.
- Prompt and schema hashes.
- Alert and label hashes.
- Python and platform information.

Cached responses are keyed by provider, model, digest, inference settings, prompt, alert context, retrieval settings, alert/label hashes, threshold, enrichment/guard modes, and hashes of the schema, guard, policy, and context implementation. Cached JSON is checked for valid Pydantic verdict and metadata fields before use. Writes are atomic, and corrupted or partial cache entries are ignored and rebuilt.
Run directories use collision-resistant UTC timestamps so repeated runs can coexist.

Use `--no-cache` for repeatability and benchmark runs.

## 10. Development and holdout evaluation

Use the development split for:

- Model comparison.
- Prompt selection.
- Threshold selection.
- Retrieval ablation.
- Stopping decisions.

Do not tune against the test split.

Development and test alert IDs, groups, and source files are checked by `scripts/check_leakage.py`. CI fails on shared IDs or groups and on source-file overlap. Source-file overlap should not be allowed between splits.

Run a final test pass only after the configuration is frozen:

```powershell
python -m triageforge run --provider local --model gemma4:e4b --split test --final --no-cache --tag final
```

The evaluator is [`eval/score.py`](eval/score.py). It calculates:

- Precision, recall, F1, and false-positive rate.
- Missed attacks.
- Queue reduction.
- Model-only and end-to-end results.
- Bootstrap confidence intervals.
- PR-AUC.
- Technique-ID accuracy.

The project also provides grouped bootstrap and McNemar comparisons. These measures should be interpreted alongside the small, deliberately asymmetric laboratory dataset.

## 11. Benchmark commands

```powershell
# Create model comparison runs
python scripts/benchmark_models.py --split dev30 --repeats 2 --tag consist1

# Summarize repeatability
python scripts/consistency.py

# Compare cached or uncached runs
python scripts/compare_runs.py RUN_A RUN_B
python scripts/compare_models.py

# Evaluate ensemble strategies
python scripts/ensemble_eval.py
```

Benchmark scripts do not substitute for a final pre-registered holdout plan.

## 12. Embedding retrieval

The embedding model is nomic-embed-text.

Build the development-only index:

```powershell
python scripts/build_index.py nomic-embed-text
```

The index stores:

- Development alert vectors.
- Alert IDs.
- Labels and groups stored as metadata.
- Sanitized context text.

It excludes source files, origin, split, and ground-truth text from the embedded representation.

Retriever behavior is:

- Exclude the current alert.
- Exclude its group.
- Return the top `k` similar development examples.
- Mark examples as historical context rather than proof.
- Never validate model evidence against retrieved text.

Run retrieval experiments with:

```powershell
python -m triageforge run --provider local --model gemma4:e4b --split dev30 --retrieval labels --k 3
python -m triageforge run --provider local --model gemma4:e4b --split dev30 --retrieval nolabels --k 3
```

## 13. Prompt-injection testing

The synthetic injection suite is [`data/injection_tests.json`](data/injection_tests.json). Run it with:

```powershell
python scripts/run_injection.py gullible gullible v1_guarded
python scripts/run_injection.py local foundation-sec:8b-instruct v1_guarded
python scripts/run_injection.py local gemma4:e4b v1_guarded
```

To test the unwrapped prompt:

```powershell
python scripts/run_injection.py local gemma4:e4b v0_naive nowrap
```

The suite should be used to verify behavior, not as proof of complete prompt-injection resistance.

## 14. Reporting

Generate a sample report from a completed run:

```powershell
python scripts/make_report.py RUN_ID
```

The report is written to [`docs/report.html`](docs/report.html). Report values are HTML-escaped before rendering.

Review:

- [`docs/SYSTEM_CARD.md`](docs/SYSTEM_CARD.md) for scope and limitations.
- [`docs/threat_model.md`](docs/threat_model.md) for controls and attack surfaces.
- [`docs/methodology.md`](docs/methodology.md) for labeling and metrics.
- [`docs/hardware.md`](docs/hardware.md) for execution constraints.
- [`docs/decisions.md`](docs/decisions.md) for project decisions.

## 15. Testing

Run the local quality checks:

```powershell
python -m pytest
python -m ruff check .
python -m pip check
python -m compileall -q src tests scripts eval
python scripts/check_leakage.py
```

CI runs on Python 3.11 and 3.12. It installs dependencies and the editable package, then runs Ruff, compilation, `pip check`, the mock demo, the source-isolation/label leakage checker, and pytest.

CI tests use mock providers and local unit fixtures. They do not require Ollama or a live model.

## 16. Data handling

Do not commit:

- Raw EVTX files.
- Real or lab credential-bearing datasets.
- Host-specific screenshots containing sensitive values.
- Raw model responses.
- Embedding files.
- Ollama credentials or API keys.
- Unreviewed run data containing live telemetry.

The `.gitignore` excludes the main private artifact classes. Before publishing evidence, manually review screenshots, report pages, and raw response files.

## 17. Deployment limits

TriageForge should remain a decision-support research tool because:

- The dataset is small and highly imbalanced.
- Lab prevalence does not represent enterprise prevalence.
- CPU latency is too slow for real-time SOC queues.
- Historical benchmark source-file overlap is a limitation; the revised split eliminates it and requires rerunning benchmarks.
- Neighbor-event context needs stronger field-level sanitization.
- Model behavior varies across repeats and versions.
- Queue reduction may be zero when the model conservatively escalates benign lookalikes.
- Automated closure and remediation are intentionally outside scope.
