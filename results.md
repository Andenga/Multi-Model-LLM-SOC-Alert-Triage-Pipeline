# TriageForge Results

## Summary

The project evaluated local Ollama models on a 272-alert lab dataset containing 248 false positives and 24 true positives.

The 120-alert holdout run used:

- Gemma4 E4B.
- Ollama 0.40.23.
- Temperature 0.
- The guarded prompt.
- The 0.85 confidence threshold.

## Holdout outcome

- True positives: 20.
- True positives escalated: 20.
- False positives: 100.
- False positives escalated: 100.
- Missed attacks: 0.
- Recall: 100%.
- Queue reduction: 0%.
- Median latency: 73.67 seconds.
- P95 latency: 123.97 seconds.

## Interpretation

The final model had perfect laboratory recall but no false-positive reduction. The result is conservative and unsuitable for live SOC queue operation without substantially better context, tuning, and a larger external validation set.
