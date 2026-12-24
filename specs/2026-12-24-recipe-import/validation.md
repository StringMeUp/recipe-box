# Step 5.1: Daily recipe import: validation

Run with `docker compose up -d --wait` running, `.env` copied from `.env.example`, and `.venv` active in `backend/`.

```bash
git diff --name-only main...HEAD
pytest -v
uvicorn app.main:app --reload
```

- [ ] The diff lists only `specs/`, `README.md`, `.env.example`, `docker-compose.yml`, `.github/workflows/ci.yml`, `n8n/`, `backend/app/` and `backend/tests/`
- [ ] `pytest` passes, the new import tests included
- [ ] Each of these makes a test fail when broken on purpose (then put back): the key check, `ON CONFLICT` (a duplicate creates a row or fails), `owner_id` left null
- [ ] With the server running: the README's `curl` example twice gives `201`, then `200`, with one row; a wrong key gives `401`
- [ ] The workflow, imported into the local n8n and run by hand, adds 3 recipes with `external_id` set, `owner_id` null and one tag each, and `GET /api/recipes` lists them
- [ ] A second run adds up to 3 more and no `external_id` appears twice
- [ ] With the workflow published, the webhook with a wrong `X-Webhook-Secret` gives `403` and imports nothing; with the right one it imports 3
- [ ] `n8n/import-recipes.json` contains no key, secret or address
- [ ] `npm test` and `npm run build` in `frontend/` still pass
- [ ] Rows from these checks are deleted afterward
