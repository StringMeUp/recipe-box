# Embedding model in the backend

**Decision (25 Dec):** vectors come from nomic-embed-text v1.5 (open source, 768 dimensions, quantized) through `fastembed` inside the API, downloaded at build time.
**Why:** no paid embedding service and no Ollama. A memory check in a 512 MB container peaked at 361 MB, so it fits Render's free plan.

[[8.1 Embedding endpoint and pgvector]] · [[Home]]
