# Embedding and Retrieval Design

## Model

The retrieval implementation uses `nomic-embed-text` through Ollama's local embedding API.

Each development alert is converted to text using the same context builder used for inference, with enrichment disabled. The resulting vectors are stored locally under `data/embeddings/`.

## Text and leakage controls

Indexed text contains:

- Rule title and level.
- Rule tags.
- Allowlisted event fields.
- Hostname masking.
- `C:\Users\<name>` path masking.
- Redacted supported identity fields.

The index metadata stores alert ID, label, group, and text. Source file, origin, split, and ground-truth labels are not embedded in the vector text.

## Retrieval behavior

For a query:

- The current alert is excluded.
- Its group is excluded.
- The nearest development examples are returned.
- Results may show labels or omit labels based on retrieval mode.
- Retrieved text is explicitly marked as historical context, not evidence.

Evidence validation always uses the current alert context, never retrieved references.

## Operational findings

The index built before the source-file-isolated split contained 107 alerts that had since moved to the test split. It has been rebuilt from development alerts only, and `tests/test_abstain.py` now checks this. Retrieval results still need to be rerun.

The recorded retrieval experiment increased latency while not providing a measurable precision improvement on the development benchmark. Retrieval remains optional and experimental.

## Model name matching

Ollama lists the embedding model as `nomic-embed-text:latest`. `model_identity` in `src/triageforge/manifest.py` now accepts that tag when no tag is given.
