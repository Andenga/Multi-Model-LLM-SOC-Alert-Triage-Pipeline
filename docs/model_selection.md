TriageForge Model Selection & Development Benchmark (Stage 10A)

This document records the candidate models evaluated on the dev split (n = 152 labeled alerts; n = 21 in eval/dev30.csv), their exact pinned digests and licenses, the Stage 10A benchmark results (bench1 and consist1), and the selection of gemma4:e4b under our pre-registered rules in eval/MODEL_PLAN.md.

1. Candidate Models, Sources & Licenses

All models were executed locally via Ollama (0.40.22) on an Intel Core i7-8650U (4 Cores, 15.85 GB RAM, 100% CPU execution, VMware VM powered off) with temperature: 0, seed: 42, format: json, num_ctx: 4096, and num_predict: 600.

Role	Model Tag	Vendor / Publisher	Exact Digest (SHA-256)	Quantization	Disk Size	License	Selection Rationale
Security Specialist
	foundation-sec:8b-instruct	Cisco Foundation AI (fdtn-ai/Foundation-Sec-1.1-8B-Instruct-Q4_K_M-GGUF)	f2800f91a55274bf09f2508e3a6ef1b73716ccda720501f984f85a0053839374	Q4_K_M	4.9 GB	Apache-2.0 / Cisco Foundation AI terms	Domain-tuned Llama-3.1-8B security model; tests hypothesis H1 that cybersecurity pretraining reduces missed attacks.
General Primary
	qwen3.5:4b	Alibaba (ollama.com/library/qwen3.5)	d8b0f5e9760c... (see locked_models.json)	Q4_K_M	3.4 GB	Apache-2.0	Compact general-purpose baseline (think: false); substituted for qwen3.5:9b to fit 15.85 GB RAM CPU throughput constraints.
Compact Comparator
	gemma4:e4b	Google (ollama.com/library/gemma4)	dc35e8d9c6061baa6f0fa870975ab6932e2542b579b13ea0f199fa4bb7300c9c	Q4_K_M	6.6 GB	Apache-2.0	Third distinct model family (think: false); substituted for gpt-oss:20b per the < 16 GB RAM hardware rule to avoid disk paging.


2. Development Benchmark Leaderboard (tag: bench1, split: dev, n = 152)

Run IDs:
• gemma4:e4b: 20261218_024457_full_gemma4-e4b_dev_r1
• foundation-sec:8b-instruct: 20261217_201335_full_foundation-sec-8b-instruct_dev_r1
• qwen3.5:4b: 20261217_161237_full_qwen3.5-4b_dev_r1

Rank	Model ID	Quant	n	Missed (End-to-End)	Missed (Model-Only)	Recall	Precision	FPR	F1	PR-AUC	Parse Fail	Evidence Fail	Technique Match	p50 Latency	p95 Latency	Gen tok/s	Peak RAM	Eligible
1
	gemma4:e4b@dc35e8d9c606	Q4_K_M	152	0	0	1.000	0.026	1.000	0.051	0.134	0.000	0.092	1.000	51.04s	71.87s	6.6	1.84 GB	True
2
	foundation-sec:8b-instruct@f2800f91a552	Q4_K_M	152	0	0	1.000	0.026	1.000	0.051	0.040	0.000	0.191	0.750	139.31s	176.64s	2.6	5.20 GB	True
3
	qwen3.5:4b@d8b0f5e9760c	Q4_K_M	152	1	1	0.750	0.026	0.770	0.050	0.105	0.000	0.099	0.750	85.67s	124.43s	3.7	2.93 GB	False


Paired McNemar Tests (dev, n = 152)

• qwen3.5:4b vs. foundation-sec:8b-instruct (a-only-right, b-only-right, p): (34, 1, p = 2.10e-09)
• qwen3.5:4b vs. gemma4:e4b (a-only-right, b-only-right, p): (34, 1, p = 2.10e-09)
• foundation-sec:8b-instruct vs. gemma4:e4b (a-only-right, b-only-right, p): (0, 0, p = 1.0)

3. Temperature-Zero Repeatability (tag: consist1, split: dev30, n = 21)

Evaluated across repeated runs at temperature: 0:

Model	Temp	Repeats	Identical Verdict	Identical Decision	Evidence Valid	Confidence SD	Attacks Called Benign in Any Repeat
gemma4:e4b
	0	2	1.000	1.000	1.000	0.133	0
foundation-sec:8b-instruct
	0	2	1.000	1.000	0.857	0.003	0
qwen3.5:4b
	0	2	1.000	0.905	0.857	0.024	1


4. Winner Selection Rationale: Why gemma4:e4b Won

Following the ordered selection criteria pre-registered in eval/MODEL_PLAN.md (Section 6):
1. Safety Eligibility (missed_max == 0):
	• qwen3.5:4b was disqualified (eligible = False) because it missed 1 true attack (recall = 0.750) both before and after policy guardrails, and also flipped 1 attack to likely_benign during repeatability testing (consist1).
	• Both gemma4:e4b and foundation-sec:8b-instruct achieved zero missed attacks (recall = 1.000) both model-only and end-to-end, disproving H1 on this dev set (the security-specialist model did not outperform the best general model on recall).
2. Grounding & ATT&CK Accuracy (Tie-Breaker):
	• Between the two zero-miss models, gemma4:e4b cut evidence hallucination errors by more than half (evidence_fail = 0.092 vs. 0.191 for foundation-sec:8b-instruct), achieved 100% MITRE ATT&CK technique match (1.000 vs. 0.750), and achieved higher ranking discrimination (PR-AUC = 0.134 vs. 0.040).
3. Operational Efficiency on CPU Hardware:
	• gemma4:e4b was 2.73× faster than foundation-sec:8b-instruct (51.04s median latency and 6.6 tok/s vs. 139.31s and 2.6 tok/s) and used 65% less loaded RAM (1.84 GB vs. 5.20 GB).
4. Repeatability (H2 Confirmed for Winner):
	• At temperature: 0, gemma4:e4b achieved 100% identical verdicts and decisions (1.000) across repeats with zero attacks misclassified as benign.

5. Key Trade-Offs & Observations for Downstream Stages

• Conservatism vs. Queue Reduction (FPR = 1.00): Under the default 0.85 confidence threshold, both gemma4:e4b and foundation-sec:8b-instruct erred heavily on the side of caution (suspicious or likely_malicious), escalating all 152 dev alerts (queue_reduction = 0.00). Conversely, qwen3.5:4b aggressively deprioritized 34 benign alerts (FPR = 0.770), resulting in a statistically significant McNemar difference (p = 2.10e-09), at the cost of 1 missed attack.
• Implications for Stage 10B & 10D:
	• Stage 10B (Retrieval): Tests whether showing gemma4:e4b similar reviewed benign alerts (v2_retrieval) helps it safely deprioritize false positives without introducing missed attacks.
	• Stage 10D (Multi-Model Ensembles): Tests whether combining qwen3.5:4b (fast benign filtering) with gemma4:e4b or foundation-sec:8b-instruct (cascade_confirm / all_agree / specialist_second_opinion) captures qwen3.5:4b's queue reduction while preserving 0 missed attacks.