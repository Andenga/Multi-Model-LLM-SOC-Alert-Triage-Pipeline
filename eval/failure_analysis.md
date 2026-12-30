# TriageForge Holdout Failure Analysis

**Historical analysis:** This failure analysis describes the earlier 120-alert holdout. The revised source-isolated holdout has 180 test alerts and has not yet been benchmarked.

The Gemma4 holdout run contained 20 true positives and 100 false positives.

## Missed attacks

- Missed attacks: 0.
- True attacks escalated: 20/20.

## False-positive escalations

All 100 false positives were escalated. The dominant failure mode was over-conservative classification of ordinary discovery or administrative activity from single-event context.

The result is operationally conservative but provides no automated queue reduction.

## Evidence grounding

Thirteen alerts contained evidence that was not verbatim in the current scrubbed alert context. The guard flagged these as `evidence_not_in_alert` and escalated them.

## Parse failure

One alert exceeded the timeout or format path and fell back to a suspicious, human-review verdict. The run did not drop the row.

## Tuning discipline

Holdout labels, prompts, thresholds, and policy were not changed after inspecting the final test result. Sigma tuning proposals are hypotheses requiring independent future validation.

## Development failures, prompt `v3_abstain` (29 December 2026)

Provisional: these runs have many parse failures and must be repeated before they are treated as final.

### Parse failures

| Model | `insufficient_evidence` verdicts | Of which parse failures | Observed cause |
| --- | ---: | ---: | --- |
| qwen3.5:4b | 19 | 19 | Reply finished but was rejected |
| gemma4:e4b | 29 | 28 | Reply finished but was rejected |
| foundation-sec:8b-instruct | 5 | 5 | Reply truncated at the token limit |

These counts must not be reported as model uncertainty.

### Qwen false positives (49)

29 were judged `likely_malicious`, 19 were `insufficient_evidence` (parse failures) and 1 was `likely_benign`. In the sample reviewed, causes included visible Atomic Red Team activity, log clearing, and PowerShell loading libraries from a path the context does not show.
