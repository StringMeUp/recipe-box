# Render plus n8n Cloud

**Decision (25 Dec):** Render's free plan hosts Postgres, the API and the static site, created by Terraform. n8n runs on n8n Cloud instead of Render.
**Why:** n8n on a free, sleeping Render service would need extra tuning and a wake-up schedule. n8n Cloud doesn't sleep, so its own daily schedule runs. Its 14-day trial covers the submission on Sun 10 January.

[[9.1 Preparation and re-plan]] · [[9.2 First deployment on Render]] · [[9.3 Workflows on n8n Cloud]] · [[Home]]
