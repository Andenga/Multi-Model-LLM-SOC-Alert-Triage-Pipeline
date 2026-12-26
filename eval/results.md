# TriageForge Evaluation Summary

## Development benchmark

**Historical benchmark:** These counts come from the earlier 152-development/120-holdout split and should not be treated as results for the revised source-isolated split.

The development benchmark contained 152 labeled alerts.

| Model | Missed attacks | Recall | False-positive rate | Evidence failure | Median seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| gemma4:e4b | 0 | 1.000 | 1.000 | 9.2% | 51.04 |
| foundation-sec:8b-instruct | 0 | 1.000 | 1.000 | 19.1% | 139.31 |
| qwen3.5:4b | 1 | 0.750 | 0.770 | 9.9% | 85.67 |

Gemma4 was the recorded development winner based on zero missed attacks, evidence validity, repeatability, and CPU latency.

## Holdout benchmark

The holdout run contained 120 alerts: 20 true positives and 100 false positives.

| Configuration | Recall | False-positive rate | Queue reduction | Missed attacks |
| --- | ---: | ---: | ---: | ---: |
| Escalate everything | 1.000 | 1.000 | 0.000 | 0 |
| Sigma medium+ baseline | 0.850 | 0.530 | 0.417 | 3 |
| Gemma4 full pipeline | 1.000 | 1.000 | 0.000 | 0 |

Gemma4 achieved no missed attacks but escalated every false positive. It did not reduce the queue.

## Holdout reliability

- Parse or timeout failure: 1 alert.
- Non-verbatim evidence: 13 alerts.
- Median latency: 73.67 seconds.
- P95 latency: 123.97 seconds.

These results are laboratory findings, not proof of enterprise production performance.
