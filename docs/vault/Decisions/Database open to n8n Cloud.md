# Database open to n8n Cloud

**Decision (26 Dec):** the Render database accepts connections from n8n Cloud's shared address ranges. An accepted risk.
**Why it's acceptable:** n8n logs in as `n8n_rag`, which can read only public recipes and tags and write only `embedding`. A long random password and SSL protect it; at worst, embeddings get spoiled and the next run repairs them.

[[9.3 Workflows on n8n Cloud]] · [[Home]]
