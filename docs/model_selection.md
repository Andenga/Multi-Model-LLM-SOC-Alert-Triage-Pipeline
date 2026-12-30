# Model Selection

## Enabled models

| Model | Role | Quantization | Exact digest |
| --- | --- | --- | --- |
| `gemma4:e4b` | Compact comparator | Q4_K_M | `dc35e8d9c6061baa6f0fa870975ab6932e2542b579b13ea0f199fa4bb7300c9c` |
| `foundation-sec:8b-instruct` | Security-specialist | Q4_K_M | `f2800f91a55274bf09f2508e3a6ef1b73716ccda720501f984f85a0053839374` |
| `qwen3.5:4b` | General-purpose | Q4_K_M | `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04` |

The registry is [`config/models.yaml`](../config/models.yaml). Exact identities are recorded in [`eval/model_bench/locked_models.json`](../eval/model_bench/locked_models.json).

## Development benchmark

**Historical benchmark:** This table used the earlier development split and predates source-file isolation.

On 152 development alerts:

| Model | Missed attacks | Recall | FPR | Evidence failure | Median seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| gemma4:e4b | 0 | 1.000 | 1.000 | 0.092 | 51.04 |
| foundation-sec:8b-instruct | 0 | 1.000 | 1.000 | 0.191 | 139.31 |
| qwen3.5:4b | 1 | 0.750 | 0.770 | 0.099 | 85.67 |

Gemma4 and Foundation-Sec met the initial no-missed-attack development criterion. Gemma4 was selected because it had fewer evidence failures, faster CPU latency, and 100% repeatability in its repeated development subset.

## Repeatability

At temperature zero on `dev30`:

- Gemma4: 100% identical verdict and decision repeats.
- Foundation-Sec: 100% identical verdict and decision repeats.
- Qwen 3.5: 100% identical verdict but 90.5% identical decision repeats.

These results describe the recorded subset and CPU environment, not universal model behavior.

## Selection limitations

All three models operated under the conservative policy. Gemma4 and Foundation-Sec escalated all development alerts in their recorded runs, producing 0 queue reduction. Qwen 3.5 reduced some benign alerts but missed an attack.

## Development run, 92 alerts, prompt `v3_abstain` (29 December 2026)

Provisional: these runs have many parse failures and must be repeated before they are treated as final.

| Model | Missed attacks (of 12) | False positives escalated (of 80) | Queue reduction | Parse failures | Injections deprioritized (of 18) |
| --- | ---: | ---: | ---: | ---: | ---: |
| qwen3.5:4b | 0 | 49 | 34% | 19 | 4 |
| gemma4:e4b | 0 | 80 | 0% | 28 | 2 |
| foundation-sec:8b-instruct | 0 | 80 | 0% | 5 | 1 |

For comparison, the Sigma medium+ rule on the same alerts missed 2 attacks and reduced the queue by 41%.

No final model has been selected on these results. Qwen 3.5 is the only one that reduced the queue, but it was the most easily injected.

Run IDs:

- `20261229_124433_065264_full_gemma4-e4b_dev_r1`
- `20261229_173719_329001_full_foundation-sec-8b-instruct_dev_r1`
- `20261229_234923_372756_full_qwen3.5-4b_dev_r1`
