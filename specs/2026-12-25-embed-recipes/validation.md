# Step 8.2: n8n workflow "Embed recipes": validation

Run with `docker compose up -d --wait`, `.venv` active in `backend/`, the model downloaded, and the backend running for the live checks.

```bash
git diff --name-only main...HEAD
pytest -v
```

- [x] The diff lists only `specs/`, `README.md`, `docker-compose.yml`, `n8n/`, `backend/app/`, `backend/alembic/env.py` and `backend/tests/`
- [x] `pytest` passes, the new tests included, with no request to n8n
- [x] Each of these makes a test fail when broken on purpose (then put back): the clear on `PUT` left out, the call made for a duplicate import, an n8n error let through
- [x] `n8n/embed-recipes.json` and `n8n/rag-role.sql` contain no password, key, secret or instance id
- [x] Locally, `n8n_rag` can't read `users` (`permission denied`)
- [x] Run by hand, "Embed recipes" gives every local recipe an embedding of 768 numbers; a second run embeds nothing and doesn't call the backend
- [x] Published: the webhook with a wrong secret answers `403`; with the right one `202`
- [x] Editing a recipe in the app clears its embedding, and within a few seconds it has a new one (the webhook did it, not the hourly run)
- [x] With n8n stopped, creating a recipe still works; after n8n is back, a run by hand embeds it
- [x] `npm test` and `npm run build` in `frontend/` still pass
- [x] `/ui-check` runs clean at desktop and phone width: every page, login and logout, no console errors and no unexpected `4xx` or `5xx`

`pytest`: 211 tests pass (23 new: 14 for clearing and poking n8n, 9 for the role), and every test gets the fake n8n client. The role and the local credential were created with a password generated in the shell and never printed; a first attempt left the credential file unreadable in the n8n container, which was deleted as root before the second, working import. "Embed recipes" was built through n8n's MCP server. Its first run embedded all 52 recipes; re-embedding four random recipes in Python gave about 0.99 against each one's own stored vector and 0.6–0.7 against the others, so the vectors are paired with the right recipes. The second run stopped after the `SELECT` (0 items). The export was imported once as a throwaway copy to check it: 12 nodes, both groups, and n8n matched the credential by name. The MCP server can't delete that copy, so the user deletes it in n8n. Published, the webhook answered `403` without or with a wrong secret and `202 {"started":true}` with the right one (taken from n8n's environment, not printed). The user's backend on port 8000 had started before `.env` had `N8N_URL`, so the live checks used a second backend on port 8002 with the saved `.env`: a new recipe had a vector about 1 second after saving, and an edit had a different vector before the next query (under a second), so the webhook did it, not the hourly run. With n8n stopped, a create answered `201`, the backend logged "Could not start Embed recipes … Connection refused", and the recipe had no vector; after starting n8n, a run by hand embedded it. `/ui-check` covered every page at both widths, register, log in, log out, and writing and editing a recipe; the only non-2xx requests were the expected `404`s on `/recipes/999999`. The check users and their recipes were deleted afterward; the database is back to 52 recipes, all with an embedding.
