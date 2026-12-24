# Step 5.1: Daily recipe import: requirements

## Context
Since 4.2 the API can list, filter and favorite recipes, but the database has none until someone writes them. This step adds the import: n8n fetches 3 random meals from TheMealDB and sends each one to a new backend endpoint, protected by the ingest key. The backend owns the rules: no owner, no duplicates, known tags only. n8n only does timing, fetching and the call.

## Scope in
- `POST /api/recipes/import` (header `X-API-Key`):
  - Body `{external_id, title, ingredients, steps, image_url, tags}`. Same rules as `POST /api/recipes` for the shared fields: title 1–200 characters, ingredients and steps required, `image_url` `http`/`https` only, at most 3 tags. `external_id` is 1–50 characters.
  - A new `external_id`: saved with `owner_id` null and its tags, `201` with the recipe plus `"created": true`.
  - An `external_id` that exists: nothing changes, `200` with the existing recipe plus `"created": false`.
  - A missing or wrong key: `401`. An unknown tag: `422`. A body that breaks a rule: `422`.
- `INGEST_API_KEY` setting, required, compared in constant time.
- `n8n/import-recipes.json`, as described in `tech-stack.md` under "n8n": triggers once a day at 06:00, by hand, and by the webhook `POST /webhook/import-recipes`. The webhook answers `403` and imports nothing unless `X-Webhook-Secret` equals `IMPORT_WEBHOOK_SECRET`.
- `docker-compose.yml`: the n8n service gets `BACKEND_URL`, `INGEST_API_KEY`, `IMPORT_WEBHOOK_SECRET` and `N8N_BLOCK_ENV_ACCESS_IN_NODE=false`.
- Tests: a new recipe (owner null, tags saved), a duplicate (`200`, one row, the first version kept), an unknown tag, a missing key, a wrong key, and a body that breaks a rule.
- README: a `curl` example for the endpoint, and how to import, run and call the workflow.

## Scope out
- A bulk import (user's choice: 3 per run, as the mission says)
- n8n on Render and the GitHub Actions schedule (9.2)
- The frontend (6.1, 6.2)

## Decisions
- `INGEST_API_KEY` has no default, like `JWT_SECRET`: without it the backend refuses to start, so the endpoint is never open by mistake. CI gets a test value.
- The key is compared with `secrets.compare_digest`. A wrong key and a missing key both give `401`, with the same message.
- Saving uses `INSERT ... ON CONFLICT (external_id) DO NOTHING RETURNING id`, so two runs at once can't create a duplicate. A duplicate returns the stored recipe and never overwrites it.
- Tags are checked before the insert, so an unknown tag saves nothing.
- "The tag mapping" in the roadmap: n8n maps `strCategory` to our tag names, as `tech-stack.md` says, and tests never call n8n. The backend tests check that the given tags are saved and that an unknown one is refused.
- An imported recipe has no owner, so the `403` from 4.1 already stops anyone from changing or deleting it.
- The webhook's secret check is an IF node in n8n, not a constant-time comparison. Accepted, because n8n has one user and the secret only starts an import.
- The workflow file is checked by importing it into the local n8n and running it, not by a test.
