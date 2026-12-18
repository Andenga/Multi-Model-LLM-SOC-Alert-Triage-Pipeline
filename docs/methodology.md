# TriageForge Evaluation Methodology

## Dataset

The current label table contains 272 alerts:

- 152 development alerts.
- 120 holdout test alerts.
- 248 false positives.
- 24 true positives.

The dataset is intentionally imbalanced and is a laboratory benchmark, not a representation of enterprise SOC prevalence.

## Label definitions

- `true_positive`: alert evidence corresponds to the demonstrated attack or to activity inside the relevant atomic-run window.
- `false_positive`: the alert captures ordinary or administrative behavior rather than the documented attack.
- `ambiguous`: the available evidence is insufficient for a confident label.

Ambiguous alerts are reported but excluded from primary binary metrics.

## Split isolation

The test split is held out from model selection, prompt tuning, threshold tuning, and retrieval configuration. The CLI requires `--final` before running `test` or `all`.

The split-isolation check verifies that alert IDs and label groups do not overlap. It also reports source files shared by both splits. Source-file overlap must be considered when interpreting generalization.

## Metrics

The evaluator reports:

- Precision and recall.
- F1 and false-positive rate.
- Missed attacks.
- Queue reduction.
- Model-only and end-to-end decisions.
- PR-AUC.
- Bootstrap confidence intervals.
- McNemar paired comparisons.
- ATT&CK technique matching.

The primary safety metric is missed attacks. A configuration that misses an attack is not improved by a lower false-positive count or better operational throughput.

## Experiment rules

- Select prompts and thresholds on development data only.
- Pin model digests and record runtime versions.
- Use `--no-cache` for uncached benchmark runs.
- Keep repeated runs separately identifiable.
- Do not modify labels or configuration after inspecting holdout results.
- Preserve run manifests and raw results for auditability.

## Interpretation limits

The holdout has 20 true positives and 100 false positives. Recall estimates are therefore much more uncertain than this small dataset suggests. Zero missed attacks does not establish production safety.

At enterprise prevalence below 1%, the positive predictive value will be much lower even if laboratory recall remains high.
