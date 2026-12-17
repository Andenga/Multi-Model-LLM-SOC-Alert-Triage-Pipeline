# TriageForge Model Evaluation Plan (Pre-Registered)

## 1. Candidate Models & Pinned Identities
All models run locally via Ollama (`0.40.22`) and are pinned by SHA-256 digest in `eval/model_bench/locked_models.json`:

| Role | Model Tag | Vendor | Exact Digest | Quantization | Overrides |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Security Specialist | `foundation-sec:8b-instruct` | Cisco Foundation AI | `f2800f91a55274bf09f2508e3a6ef1b73716ccda720501f984f85a0053839374` | `Q4_K_M` | `{}` |
| General Primary | `qwen3.5:9b` | Alibaba | `56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90` | `Q4_K_M` | `think: false` |
| Compact Comparator | `gemma4:e4b` | Google | `dc35e8d9c6061baa6f0fa870975ab6932e2542b579b13ea0f199fa4bb7300c9c` | `Q4_K_M` | `think: false` |

*Hardware adaptation note:* Per the project `< 16 GB RAM` rule, `gemma4:e4b` (6.6 GB) replaced `gpt-oss:20b` (13 GB) on this 15.85 GB RAM system to prevent disk-paging stalls during CPU inference.

## 2. Hardware & Execution Protocol
- **Host Hardware:** Intel(R) Core(TM) i7-8650U CPU @ 1.90GHz (4 Cores / 8 Logical Processors), 15.85 GB RAM, Intel UHD Graphics 620 (no discrete VRAM), `100% CPU` execution (`llamacpp` runner), Windows 11 Pro Build 26300.
- **Environment State:** VMware Workstation VM powered off, AC power plugged in, High/Best Performance power mode, browsers closed.
- **System Prompt:** `prompts/v1_guarded.txt` (`<PASTE_PROMPT_SHA256>`).
- **Output Schema:** `config/json_schema_v1.json` (`<PASTE_SCHEMA_SHA256>`).
- **Inference Settings:** `temperature: 0`, `seed: 42`, `format: json`, `num_ctx: 4096`, `num_predict: 400`, `top_p: 1.0`, `top_k: 40`, `repeat_penalty: 1.0`, `keep_alive: 10m`.
- **Warm-Up & Caching:** `use_cache: false` for all benchmark runs; one unscored warm-up call (`Reply with {}`) executes at the start of each run before timing begins.

## 3. Evaluation Datasets & Repeats (Dev Split Only)
- **Headline Comparison (`bench1`):** Full `dev` split (`152` labeled alerts), 1 full pass per model (`--repeats 1`, scaled to CPU throughput of ~2.5–3 min/alert).
- **Temperature-Zero Repeatability (`consist1`):** Fixed `eval/dev30.csv` subset (`21` alerts), 3 repeats per model at `temperature: 0`.
- **Temperature Sweep (`temp1`):** `eval/dev30.csv` (`21` alerts), 2 repeats across `temperature` in `{0, 0.3, 0.7}`.
- **Strict Split Isolation:** The `test` split (`120` labeled alerts) is never touched during model selection, prompt tuning, or threshold selection.

## 4. Pre-Registered Hypotheses
- **H1 (Domain Specialization):** The cybersecurity-tuned model (`foundation-sec:8b-instruct`) will achieve lower missed-attack counts (higher recall) than the general-purpose models (`qwen3.5:9b`, `gemma4:e4b`).
- **H2 (Temperature-Zero Repeatability):** At `temperature: 0`, all models will produce at least 95% identical final decisions (`escalate` vs. `deprioritize`) across repeats on `dev30`.
- **H3 (Retrieval Impact):** Adding top-3 dev-split reference neighbors (`v2_retrieval`) will reduce false-positive escalations without increasing missed attacks.

## 5. Metrics & Failure Accounting
- **Two Distinct Comparisons:**
  - **A. Model-Only (`llm_only`):** Raw model classification before guard/policy overrides.
  - **B. End-to-End (`decision`):** Full pipeline output after output validation (`guard.py`) and deterministic safety policy (`policy.py`).
- **Failure Accounting:** Timeouts, HTTP errors, and unparseable JSON outputs are never dropped; they increment `parse_failed` / `error`, trigger one retry, and fall back to `verdict: suspicious` with `needs_human_review: true` (`decision: escalate`).
- **Drift Rule:** Any change to a model digest or Ollama runtime version is treated as a distinct model version and never merged into existing rows.

## 6. Winner Selection Rule (Ordered Priority)
1. **Hard Safety Invariant:** Reject any configuration that violates the high/critical escalation rule (`rule_level` in `{high, critical}` or `asset == critical` must always result in `escalate`).
2. **Safety First (Zero Missed Attacks):** Prefer models with `missed_max == 0` on the dev set, followed by higher recall / lower false-negative count.
3. **Triage Quality & Grounding:** Among eligible models, compare false-positive rate (FPR) and precision, followed by evidence-validity rate, parse-failure rate, and MITRE ATT&CK technique match accuracy.
4. **Operational Efficiency:** Compare p50/p95 wall-clock latency, generated tokens/sec, peak memory footprint, and temperature-zero repeatability.
5. **Supporting Metrics:** F1 and PR-AUC are reported as supporting indicators only. If no model satisfies the safety target, report that finding candidly rather than forcing a winner.


prompt: d1154d6555e8c7d05145421b49a57ebb39274ba8e0475692e71ec83f2c025213
schema: 3ae3726ab422e7ce90bbda6139c7dbf03ac62708bd010ad36c577e657c2d63e8