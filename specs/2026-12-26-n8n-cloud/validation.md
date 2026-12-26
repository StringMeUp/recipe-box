# Step 9.3: Workflows on n8n Cloud: validation

```bash
grep -n '\$env' n8n/*.json            # nothing
cd backend && pytest && cd ../frontend && npm test
cd infra && terraform fmt -check && terraform validate
git diff --name-only main...HEAD
```

- [x] No `$env` in `n8n/*.json`; `test_workflows.py` passes; backend and frontend tests pass (278 and 79)
- [x] `n8n_rag` has `CONNECTION LIMIT 5` and `statement_timeout=10s`, locally (test) and on Render (the script's `ALTER ROLE` lines; seen in DataGrip)
- [x] The accepted risk is written in `requirements.md` and in `tech-stack.md`'s Access section
- [x] The diff has no state, `.tfvars`, `.env` or secret value; the workflow files name credentials only
- [x] `terraform fmt -check` and `terraform validate` pass; `terraform plan` (run by you) showed only `N8N_URL` and the allow list. The API update then failed on a provider bug (issue #80), so `N8N_URL` was typed into the dashboard; the final plan shows no changes
- [x] Local: each webhook refuses a wrong and a missing secret; the import, embed and ask runs work against the local backend
- [x] Cloud: all three workflows are published (each webhook answers `403` without a secret); runs of the import by hand added recipes to the live site; later runs added no duplicates
- [x] Cloud: "Embed recipes" gives every live recipe an embedding (count of null embeddings is 0, checked with `psql` by you)
- [x] Live site: "Ask" answers with sources ("Sources" heading, `[n]` links work)
- [x] Live site: saving a recipe starts the embed webhook (recipes imported after the credential fix got their vectors with no run by hand: `20 | 20`)
- [x] `/ui-check` on the live site: no console errors or failed requests (only the expected `404` on `/recipes/999999`), desktop and phone screenshots. Read-only: no live test user; you checked login and Ask yourself
- [x] `n8n-mcp` in Claude Code reaches the cloud instance (after a restart of Claude Code; it lists the three published Cloud workflows)
- [x] The sleeping API waits for n8n: after 20 min idle, n8n's default Accept got an instant `503` loading page, `Accept: application/json` was held 35 s and answered; the three backend nodes now send it (in the files and on Cloud)
- [ ] The daily import's next 06:00 run shows in n8n Cloud's executions (checked at the start of the next step; noted there)
