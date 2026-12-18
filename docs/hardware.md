# Hardware and Benchmark Environment

## Benchmark host

- CPU: Intel Core i7-8650U, 4 cores / 8 threads.
- RAM: 15.85 GB.
- GPU: Intel UHD Graphics 620; no dedicated GPU was used.
- Operating system: Windows 11 Pro.
- Ollama execution: CPU only.
- Storage: Ollama models on the local C: drive.

The benchmark host was not representative of a GPU-equipped production SOC environment.

## Recorded runtime context

- Development runs were recorded with Ollama 0.40.22.
- The holdout run was recorded with Ollama 0.40.23.
- Model digests remained pinned in [`eval/model_bench/locked_models.json`](../eval/model_bench/locked_models.json).
- Ollama runtime versions are treated as separate environments in run manifests.

## Performance implications

CPU inference was slow. Recorded median latency included approximately:

- Gemma4: 51 seconds on the development run and 73.67 seconds on the holdout.
- Foundation-Sec: 139 seconds on the development run.
- Qwen 3.5: 85–86 seconds on the development run.

These measurements are evidence of CPU constraints and are not latency guarantees.

