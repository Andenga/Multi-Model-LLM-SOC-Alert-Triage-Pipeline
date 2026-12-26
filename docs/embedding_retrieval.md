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

Retrieval results also need to be rerun after source-file-isolated splitting.

The recorded retrieval experiment increased latency while not providing a measurable precision improvement on the development benchmark. Retrieval remains optional and experimental.