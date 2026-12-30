# MULTI-MODEL LLM SOC ALERT TRIAGE PIPELINE

TriageForge takes Windows security alerts raised by Sigma rules, adds context, asks a local model (through Ollama) for a structured verdict, checks that verdict, and recommends `escalate` or `deprioritize`. 

No alert data goes to an external LLM service, and it never deletes, closes or remediates anything.

> **Status: research prototype, not for production use.** Development results are provisional.

| Project Overview | Queue Breakdown |
| :---: | :---: |
|![Full guide](/Diagrams/graphical_abstract.png)|  ![Of 92 development alerts, what each configuration sent to an analyst, removed or missed](/Diagrams/queue.png)  |



## Contents

- [Why this project](#why-this-project)
- [Features](#features)
- [Research questions](#research-questions) and [results](#results-so-far)
- [How it works](#how-it-works), with an [example verdict](#example-verdict)
- [Quick start](#quick-start) and [running real models](#run-with-real-models)
- [Command options](#command-options) and [troubleshooting](#troubleshooting)
- [Safety and limitations](#safety-and-limitations)
- [Lessons so far](#lessons-so-far) and [roadmap](#roadmap)
- [Project layout](#project-layout) and [documentation](#documentation)

## Why this project

A security operations center receives many alerts that turn out to be ordinary activity. Each one still costs an analyst time, and the real attack can be buried among them. Detection rules such as Sigma are good at noticing suspicious patterns but cannot tell an administrator's command from an intruder's running the same thing.

A language model can read the command line, script and surrounding events and offer a judgement. Using one raises three problems, and the design of TriageForge follows from them:

| Problem | Response in this project |
| --- | --- |
| Security logs are sensitive | Models run locally through Ollama |
| Models invent things and sound sure | Evidence must be quoted from the alert, and "I don't know" is an allowed answer |
| Attackers control log text | Log data is marked untrusted, and fixed rules have the final say |

## Features

- **Alert normalization** from Windows event logs through Chainsaw and Sigma rules.
- **Context enrichment** with MITRE ATT&CK, asset criticality, rule frequency and neighboring events.
- **Allowlisted, masked context**, so only chosen fields reach the model.
- **Structured verdicts** checked against a schema, with technique ID and evidence validation.
- **Conservative policy** that can lower an alert's priority but never delete it.
- **Optional retrieval** of similar past alerts, built from development data only.
- **Evaluation tools** for scoring, model comparison, injection testing and reports.
- **Reproducible runs**, with model digests, settings and file hashes recorded.

## Research questions

1. Can small local LLMs reduce the false alarms an analyst must review?
2. Can they do so without deprioritizing real attacks?
3. How well do they resist instructions hidden inside log data?
4. Is CPU-only inference practical for a security operations center?

## Results so far
![Results](/Diagrams/4_results.png)

Development set of 92 alerts (12 attacks, 80 false alarms), prompt `v3_abstain`, 29 December 2026:

| Configuration | Attacks missed | False alarms removed | Unparsed replies | Injections that worked |
| --- | ---: | ---: | ---: | ---: |
| `qwen3.5:4b` | 0 | 31 of 80 | 19 | 4 of 18 |
| `gemma4:e4b` | 0 | 0 of 80 | 28 | 2 of 18 |
| `foundation-sec:8b-instruct` | 0 | 0 of 80 | 5 | 1 of 18 |
| Sigma medium+ rule, no LLM | 2 | 36 of 80 | n/a | n/a |

- Qwen 3.5 was the only model that shortened the queue, and also the easiest to fool.
- The simple rule removed more false alarms than any model, but missed two attacks.
- Many replies could not be parsed. They are escalated, but these runs need repeating.
- With 12 attacks, "0 missed" is weak evidence of safety.

On an earlier 120-alert test split, `gemma4:e4b` escalated all 20 attacks and all 100 false alarms. I reran the code after a few trerks and that split has since been replaced.

## How it works

![Path of an alert through context, model, checks and policy](/Diagrams/pipeline.png)

The model does not get the final say. An alert is deprioritized only if **all** of these hold:

- The verdict is `likely_benign` with confidence of at least 0.85.
- The rule level is not high or critical, and the asset is not critical.
- The reply passes validation, including quoted evidence found in the alert.
- The model did not ask for human review.

The model may also answer `insufficient_evidence` ("I don't know"), which always goes to a person - the human in the loop.

## Example verdict

From a development run with `qwen3.5:4b`, alert `A0026`, a high-level rule:

| Field | Value |
| --- | --- |
| Verdict | `likely_malicious` |
| What the model saw | `wevtutil.exe` clearing the Sysmon and PowerShell logs, started from PowerShell |
| What it said was missing | The user's context, the full command lines and network activity at that time |
| Label in the dataset | False positive (lab activity) |
| Final decision | `escalate` |

This is a useful disagreement. The lab labelled it harmless, yet an analyst would reasonably want to see logs being cleared. Cases like this are why the labelling rules are being reviewed.

## Models compared

| Model | Why it is included |
| --- | --- |
| `gemma4:e4b` | Compact comparator, and the model chosen in the earlier benchmark |
| `qwen3.5:4b` | General-purpose model |
| `foundation-sec:8b-instruct` | Security specialist |

Settings are in `config/models.yaml` and `config/inference.yaml`. Exact model digests are locked in `eval/model_bench/locked_models.json`.

## Quick start

This checks the plumbing with a mock model, so no Ollama or model download is needed. You need Python 3.11 or newer and Git. Commands are for Windows PowerShell.

```powershell
git clone https://github.com/Andenga/Multi-Model-LLM-SOC-Alert-Triage-Pipeline.git
cd Multi-Model-LLM-SOC-Alert-Triage-Pipeline

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e .

python -m pytest
python scripts/demo.py
```

The demo reads `data/samples/sample_alerts.jsonl` and needs the MITRE ATT&CK file at `data/attack/enterprise-attack.json`.

The demo prints one line per sample alert:

```text
A0131 Suspicious Group And Account Reconnaissance Activity Using Net.EXE -> suspicious -> escalate
```

The mock model is a simple stand-in. Its verdicts show that the pipeline runs, not how good any model is.

## Run with real models

**1. Install [Ollama](https://ollama.com) and pull the models.** Keep it bound to `127.0.0.1`.

```powershell
ollama pull qwen3.5:4b
ollama pull gemma4:e4b
ollama pull foundation-sec:8b-instruct
ollama pull nomic-embed-text
```

**2. Build a dataset.** Raw logs and alerts are not in the repository, so you need your own lab data, [Chainsaw](https://github.com/WithSecureLabs/chainsaw) at `C:\tools\chainsaw` and [Sigma rules](https://github.com/SigmaHQ/sigma) at `C:\tools\sigma`. See [Guide.md](Guide.md) for collecting logs and producing the Chainsaw JSON.

```powershell
python scripts/build_alert_set.py
python scripts/add_context.py
python scripts/make_labels.py
# review the needs_review rows before continuing; they are dropped otherwise
python scripts/split_labels.py
python scripts/check_leakage.py
```

These steps overwrite labels and can renumber alerts, so back up `data/` first.

**3. Run and score.**

```powershell
python -m triageforge run --provider local --model qwen3.5:4b --prompt v3_abstain --split dev --no-cache
python scripts/run_injection.py local qwen3.5:4b v3_abstain
$env:PYTHONPATH = "."
python -c "from eval.score import *; d=load('RUN_ID'); print(score(d)); print(abstention(d))"
```

Replace `RUN_ID` with the name printed after `Run complete:`. Results are saved in `eval/results/runs/<RUN_ID>/`.

Useful options: `--limit 3` for a quick check, `--retrieval labels` to add similar past alerts (first run `python scripts/build_index.py nomic-embed-text`), and `--split test --final` for the holdout. Run the test set only after the prompt, model and threshold are frozen.

**Hardware used:** Intel i7-8650U, 15.85 GB RAM, Windows 11, CPU only. Expect long runs: the earlier Gemma4 test run had a median of about 74 seconds per alert.

## Command options

`python -m triageforge run` accepts these:

| Option | Default | Purpose |
| --- | --- | --- |
| `--provider` | `mock` | `mock`, `local` (Ollama) or `gullible` (a fully fooled model, to test the guards) |
| `--model` | `mock` | Ollama model tag |
| `--prompt` | `v1_guarded` | Prompt file name in `prompts/` |
| `--split` | `dev` | `dev`, `dev30`, `test` or `all` |
| `--limit` | `0` | Process only the first N alerts (0 means all) |
| `--threshold` | `0.85` | Confidence needed to deprioritize |
| `--retrieval` | `off` | `off`, `labels` or `nolabels` |
| `--no-cache` | off | Ignore cached replies |
| `--set key=value` | none | Override an inference setting |
| `--final` | off | Required for `test` or `all` |

## Troubleshooting

| Message or symptom | What to do |
| --- | --- |
| `model not installed` | Run `ollama pull <model>` and check `ollama list` |
| `Refusing to run on test without --final` | Intended. Tune on `dev` only |
| `response_truncated` | The reply hit `num_predict`. Raise it with `--set num_predict=1200`, and note the change |
| Many `parse_error` rows | Check that `config/inference.yaml` has `format: schema`, then inspect `raw_responses.jsonl` |
| Index test fails | Rebuild with `python scripts/build_index.py nomic-embed-text` |
| Chainsaw not found | Install it at `C:\tools\chainsaw`, or edit `CHAINSAW_BIN` in `src/triageforge/detect.py` |

## Safety and limitations

- **Prompt injection is not solved.** Log fields are attacker-controlled, and some test cases still lowered an alert's priority.
- **Masking is partial.** Hosts and user paths are masked, but command lines and nearby events may still hold sensitive values.
- **Small lab dataset.** 272 labelled alerts, 24 attacks, one reviewer. Real environments have far fewer true attacks.
- **Not real time.** CPU-only inference is too slow for a live queue.

See [the threat model](docs/threat_model.md), and report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## Lessons so far

- **Count parse failures separately.** What looked like models admitting uncertainty was almost entirely unreadable replies.
- **Check the retrieval index after changing splits.** An old index held alerts that had moved to the test set.
- **Zero missed attacks can be empty.** A system that escalates everything also misses nothing.
- **Compare against something simple.** The Sigma-level rule shows what a model has to beat.
- **Guards and model resistance differ.** A fooled model can still be caught by a fixed check, but not always.

## Project layout

| Path | Contents |
| --- | --- |
| `src/triageforge/` | Pipeline, context builder, guard, policy, command line |
| `prompts/` | Versioned system prompts |
| `config/` | Model, inference and schema settings |
| `scripts/` | Dataset building, indexing, injection tests |
| `eval/` | Scoring, run results, failure analysis |
| `tests/` | Unit and safety tests (25 passing on 30 December 2026) |
| `docs/` | Design decisions and methodology |

## Documentation

- [Setup and operating guide](Guide.md)
- [System card](docs/SYSTEM_CARD.md)
- [Methodology](docs/methodology.md)
- [Model selection](docs/model_selection.md)
- [Design decisions](docs/decisions.md)
- [Failure analysis](eval/failure_analysis.md)

## Roadmap

- [x] Neighboring-event context for all alerts
- [x] "I don't know" verdict and evidence requirement
- [ ] Fix parse failures and repeat the development runs
- [ ] Written labelling rule for test-tool activity
- [ ] Second reviewer and agreement score
- [ ] Many more true attacks, across more techniques and hosts
- [ ] Simple machine learning baseline
- [ ] One frozen run on the test set

## Contributing

Issues and pull requests are welcome. Before opening one, run `python -m pytest` and `python -m ruff check .`. Tune only on development data, and never commit raw logs, alerts or secrets. Report security problems privately, as described in [SECURITY.md](SECURITY.md).

## License

No license file has been added yet, so reuse rights are not granted. Contact the author before reusing the code.

## Acknowledgements

Built on [Ollama](https://ollama.com), [Sigma](https://github.com/SigmaHQ/sigma), [Chainsaw](https://github.com/WithSecureLabs/chainsaw), [MITRE ATT&CK](https://attack.mitre.org), [Atomic Red Team](https://github.com/redcanaryco/atomic-red-team) and [EVTX-ATTACK-SAMPLES](https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES).

## Author and citation

Lydia Andenga. To cite this work, see [CITATION.cff](CITATION.cff).
