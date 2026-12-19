# Development Model Comparison

| Rank | Model | Missed attacks | Recall | False-positive rate | Evidence failure | Median seconds |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | `gemma4:e4b` | 0 | 1.000 | 1.000 | 9.2% | 51.04 |
| 2 | `foundation-sec:8b-instruct` | 0 | 1.000 | 1.000 | 19.1% | 139.31 |
| 3 | `qwen3.5:4b` | 1 | 0.750 | 0.770 | 9.9% | 85.67 |

Gemma4 was retained as the compact development winner. This does not imply that it is suitable for production deployment.
