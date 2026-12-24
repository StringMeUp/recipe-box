# Step 5.1: Daily recipe import: validation

Run with `docker compose up -d --wait` running, `.env` copied from `.env.example`, and `.venv` active in `backend/`.

```bash
git diff --name-only main...HEAD
pytest -v
uvicorn app.main:app --reload
```

- [x] The diff lists only `specs/`, `README.md`, `.env.example`, `docker-compose.yml`, `.github/workflows/ci.yml`, `n8n/`, `backend/app/` and `backend/tests/`
- [x] `pytest` passes, the new import tests included
- [x] Each of these makes a test fail when broken on purpose (then put back): the key check, `ON CONFLICT` (a duplicate creates a row or fails), `owner_id` left null
- [x] With the server running: the README's `curl` example twice gives `201`, then `200`, with one row; a wrong key gives `401`
- [x] The workflow, imported into the local n8n and run by hand, adds 3 recipes with `external_id` set, `owner_id` null and one tag each, and `GET /api/recipes` lists them
- [x] A second run adds up to 3 more and no `external_id` appears twice
- [x] With the workflow published, the webhook with a wrong `X-Webhook-Secret` gives `403` and imports nothing; with the right one it imports 3
- [x] `n8n/import-recipes.json` contains no key, secret or address
- [x] `npm test` and `npm run build` in `frontend/` still pass
- [x] Rows from these checks are deleted afterward

PR #16 was merged after group 1 alone, so groups 2 and 3 came in a second pull request from `feature/phase-5-1-n8n-workflow`. The workflow was imported, run and published through n8n's command line (`import:workflow`, `execute`, `publish:workflow`) instead of the editor. `execute` needs `N8N_RUNNERS_BROKER_PORT` set to a free port while n8n is running. The webhook with the right secret was called from inside the container, so the secret never left it. Breaking `owner_id` first passed every test, because the owner test had no user in its database. The test now registers a user and sends their token, and fails when the import sets an owner. Docker ran on Colima, which needs the `extra_hosts` line in `docker-compose.yml` for `host.docker.internal`.
