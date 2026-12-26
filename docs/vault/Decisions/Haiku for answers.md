# Haiku for answers

**Decision (25 Dec):** the Ask agent uses Claude Haiku 5.5, not Opus.
**Why:** a few sentences from 5 recipes need no larger model; Haiku is faster (Ask has a 30-second timeout) and about 40 times cheaper. The key is an n8n credential; the backend has no Claude key.

[[8.3 Ask agent workflow]] · [[Home]]
