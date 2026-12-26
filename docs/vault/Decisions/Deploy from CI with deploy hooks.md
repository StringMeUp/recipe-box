# Deploy from CI with deploy hooks

**Decision (26 Dec):** a merge to `main` runs the tests, then calls Render's deploy hooks, waits until live and checks `/api/health`.
**Why:** a broken change never deploys. The hook URLs are secrets in GitHub; CI's Render API key can only read deploy status.

[[9.5 Deploy from CI]] · [[Home]]
