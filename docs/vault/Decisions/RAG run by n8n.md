# RAG run by n8n

**Decision (25 Dec):** "Ask" uses hybrid search (pgvector + full-text, merged with Reciprocal Rank Fusion), run by two n8n workflows: one embeds recipes, an AI Agent answers. The backend calls the agent and falls back to keyword search.
**Why:** it finds recipes by meaning as well as by words, and the first plan (Claude through the `anthropic` SDK in the backend) had no n8n part in the RAG.

[[8.1 Embedding endpoint and pgvector]] · [[8.2 Embed recipes workflow]] · [[8.3 Ask agent workflow]] · [[8.4 Ask API and page]] · [[Home]]
