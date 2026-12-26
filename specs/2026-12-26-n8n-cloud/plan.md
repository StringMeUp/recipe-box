# Step 9.3: Workflows on n8n Cloud: plan

The step has one commit for everything below.

1. **Local credentials (you)**
   - In the local n8n, create the four Header Auth credentials from `.env` (names in `requirements.md`).

2. **Workflows**
   - Through the local n8n's MCP server, change the three workflows as in `requirements.md`. Set each backend URL to the local address for testing, then export them with the live address, in the same shape as now: no ids, no instance data, credentials named but without secrets.
   - `backend/tests/test_workflows.py`.
   - `n8n/rag-role.sql`: connection limit and statement timeout; a test in `test_rag_role.py`; run the script again on the local database.
   - `docker-compose.yml` without the n8n env vars, and `.env.example` without `BACKEND_URL`. `docker compose up -d`.
   - Local check: a wrong and a missing secret on each webhook are refused (note the status). The import, embed and ask runs work end to end against the local backend.

3. **Terraform and `.mcp.json`**
   - The `n8n_url` and `n8n_cloud_cidrs` locals; `N8N_URL` on the API; the joined allow list. Run `terraform fmt` and `terraform validate`.
   - `n8n-mcp` → the cloud address, once you have the instance.

4. **Docs**
   - README: the local n8n steps (credentials, the URL edit) and "n8n Cloud" under "Deploy to Render" (role, credentials, import, publish, `terraform apply`). The live "Ask" note.
   - `tech-stack.md`: "For all workflows", "Environment variables", the webhook status (if it differs), and the accepted risk with the role's limits in "Access".

5. **Cloud rollout (you, Claude watches)**
   - Create the n8n Cloud trial and tell me its address. Then `terraform apply`, the role on Render, the credentials, the import and publish.
   - The import run by hand on Cloud, then embed, then Ask on the live site.

6. **Live check and commit**
   - Run `validation.md` and `/ui-check` on the live site, tick, and add ✅ on 9.3 in the roadmap.
   - Commit: "Run the workflows on n8n Cloud"
