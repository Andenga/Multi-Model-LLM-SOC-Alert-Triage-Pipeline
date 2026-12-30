# TriageForge System Card

## Intended use

TriageForge is a local, decision-support research pipeline for SOC alert triage. It enriches normalized Sigma alerts with ATT&CK and asset context, requests a structured verdict from local Ollama models, validates output, and returns an escalation or deprioritization recommendation.

It is not a production SIEM integration and must not automatically close, delete, quarantine, or remediate alerts.

## Architecture

- Normalize EVTX or Windows event-derived alerts.
- Build allowlisted, sanitized context.
- Request a structured Pydantic-compatible verdict.
- Validate technique IDs and evidence against the current alert.
- Apply deterministic escalation backstops.
- Preserve run manifests and benchmark artifacts.

## Safety controls

- Source-file names are excluded from model context.
- Disallowed fields are omitted instead of included as a fallback.
- Host names, user paths, and supported identity fields are masked.
- Model output forbids extra properties.
- Evidence must occur verbatim in the scrubbed alert context.
- Benign and malicious verdicts must quote evidence.
- The model may answer `insufficient_evidence`, which always escalates.
- Instruction-like text in alert data forces escalation.
- High/critical rules and critical assets always escalate.
- Validation failures and human-review flags always escalate.
- Low/medium non-critical alerts may be deprioritized only with a benign verdict and confidence of at least 0.85.

## Evaluated environment

Primary benchmark model so far: `gemma4:e4b`. The choice is under review (see `model_selection.md`).

Development comparators:

- `foundation-sec:8b-instruct`
- `qwen3.5:4b`

Hardware: Intel i7-8650U, 15.85 GB RAM, Windows 11, CPU-only Ollama execution.

## Recorded holdout result

The result below is historical: it used the earlier 120-alert split. The current
source-isolated split has 180 test alerts and must be benchmarked again.

- 20 true positives escalated.
- 0 missed attacks.
- 100 false positives escalated.
- 0% queue reduction.
- 100% false-positive rate.
- 73.67-second median alert latency.
- 123.97-second p95 latency.

The static Sigma medium+ baseline missed 3 of 20 attacks. This comparison does not make TriageForge suitable for a live queue without further engineering.

## Limitations

- The 272-alert lab dataset is small and highly imbalanced.
- The test attack prevalence is much higher than typical enterprise prevalence.
- The lab used a single-reviewer labeling process.
- The historical benchmark used a split whose source-file profiles overlap; the current split is source-isolated and must be re-benchmarked.
- CPU latency is unsuitable for real-time operations.
- Neighbor events are now attached, but their field-level sanitization is incomplete.
- Prompt injection still lowered the priority of some test cases (see `threat_model.md`).
- Many model replies fail to parse, which inflates the `insufficient_evidence` count.
- Model updates and runtime updates require rerunning benchmarks.