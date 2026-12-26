# Security Policy

## Project status

TriageForge is an academic and portfolio research prototype. It is not a production security tool and should not be deployed in a live enterprise environment without independent security review and hardening.

## Local execution and data handling

- Ollama inference is intended to remain local and bound to `127.0.0.1`.
- No external LLM API is required.
- Raw EVTX files, alert datasets, embeddings, evidence, cache files, and raw model responses are excluded or should remain excluded from public repositories.
- Prompt context is allowlisted and sanitized, but does not guarantee removal of every sensitive value in an attacker-controlled command or script block.
- Static reports escape model and alert text before rendering.
- Cache entries are written atomically and validated before use. Cache and raw response artifacts must remain private.

## Reporting a vulnerability

Do not open a public issue for a suspected security vulnerability.

Use GitHub Private Vulnerability Reporting under the Security tab, or contact the repository maintainer through GitHub.
