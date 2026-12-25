# Step 8.2: n8n workflow "Embed recipes": requirements

## Context
Step 8.1 added `POST /api/embeddings` and the empty `recipes.embedding vector(768)` column. This step fills it: an n8n workflow reads recipes without an embedding, gets their vectors from the backend and saves them, logged in to Postgres as a role that can write nothing else. The backend keeps vectors fresh: saving a recipe clears its old vector and pokes the workflow. Step 8.3's agent then searches real vectors.

## Scope in
- **`n8n/rag-role.sql`**, plain SQL, run by hand with `psql` after the migrations; the password is set afterward with `\password n8n_rag`, which asks for it:
  - creates the role `n8n_rag` (LOGIN) if it's missing, so running it again is safe
  - `SELECT` on `recipes`, `tags` and `recipe_tags`; `UPDATE (embedding)` on `recipes`; nothing on `users` or `favorites`
- **`n8n/embed-recipes.json`** ("Embed recipes"):
  - triggers: every hour, by hand, and `POST /webhook/embed-recipes`. The webhook answers `403` unless `X-Webhook-Secret` equals `EMBED_WEBHOOK_SECRET`; otherwise it answers `202 {"started": true}` at once and works on, so the backend never waits for the embedding
  - one `SELECT` of up to 200 recipes whose `embedding` is null, oldest first, with their tags and `updated_at::text`, through the credential `Recipe Box DB (n8n_rag)`
  - "Loop Over Items" in batches of 10. For each batch: build one text per recipe (labelled lines `Title`, `Description`, `Ingredients` (comma-separated), `Tags`, `Cooking time`; empty ones left out; cut at 8000 characters), call `POST {BACKEND_URL}/api/embeddings` with `"kind": "document"` and the ingest key, then for each recipe run `UPDATE recipes SET embedding = $1::vector WHERE id = $2 AND updated_at = $3::timestamptz AND embedding IS NULL`, with query parameters
  - a run with nothing to embed ends without calling the backend
- **Backend after a save** (`POST /api/recipes`, `PUT /api/recipes/{id}`, and `POST /api/recipes/import` when it creates a recipe):
  - `PUT` runs `UPDATE recipes SET embedding = NULL` in the same transaction as the edit. A new recipe already has no embedding.
  - after the response, a FastAPI background task calls `POST {N8N_URL}/webhook/embed-recipes` with `X-Webhook-Secret: EMBED_WEBHOOK_SECRET` and a 5-second timeout. Any failure is logged as a warning and ignored. With `N8N_URL` empty there's no call.
  - no call for an import that already existed, a delete, a favorite, or a refused request (`401`, `403`, `404`, `422`)
- **`backend/app/services/n8n.py`:** the small n8n client (`start_embedding()`), given to the routers as a FastAPI dependency so tests can swap it. Settings `N8N_URL` and `EMBED_WEBHOOK_SECRET` (both default empty).
- **`docker-compose.yml`:** n8n gets `EMBED_WEBHOOK_SECRET` from `.env`.
- **Tests** (no n8n, no network):
  - a `conftest.py` fixture replaces the n8n client in every test, so no test can call n8n
  - create, update and a new import call `start_embedding` once; a duplicate import, a delete, a favorite and refused requests don't
  - `PUT` clears a stored embedding and moves `updated_at`, also when only the tags change
  - a failing n8n client still gives `201` / `200` and the recipe is saved
  - the real client, through `httpx.MockTransport`: the URL, the header and the timeout; no request with `N8N_URL` empty; a connection error or a `500` is logged, not raised
  - the role, on `recipes_test`: created by the script, `n8n_rag` can read `recipes` and update `embedding`, and is refused on `title`, on `users` and on `DELETE`
- **README:** creating the role and the credential, importing and publishing the workflow, trying the webhook, and checking that every recipe has an embedding.

## Scope out
- Searching vectors and the Ask agent (8.3); the Ask API and page (8.4)
- The role, credentials and workflows on Render (9.2)
- Re-embedding after a model change (there is one model)

## Decisions
- **The user chose:** one `SELECT` of up to 200 and batches of 10, instead of a loop that re-queries (`tech-stack.md` is reworded to match; the limits stay 10 per batch and 200 per run). A recipe edited during a run is left for the next run, which its own webhook call starts. Locally, Claude creates the role and imports the credential with a random password that's never printed; the README describes the manual way, which 9.2 uses on Render.
- **`updated_at::text`, compared as `$3::timestamptz`:** Postgres keeps microseconds, but n8n turns timestamps into JavaScript dates, which keep milliseconds. Passing the date back would never match, and no vector would ever be saved. As text, the value comes back exactly.
- **`PUT` moves `updated_at` on every edit, tags-only included:** otherwise a run that had read the old version could save a vector with the old tags. *Found during the build:* `update_recipe` has done this since 4.1, so no code changed for it; a test now pins it, because 8.2 depends on it.
- **The webhook answers at once (`202`),** then the workflow embeds. Embedding all 52 local recipes takes longer than the backend's 5-second timeout, and the backend doesn't need the result.
- **The role is a hand-run script, not a migration** (as in `tech-stack.md`). It grants nothing on `users`, so n8n can't read password hashes. *Changed during the build:* the Mac has no `psql` (it's run inside the Postgres container), and a test can't run `psql` commands. So the script is plain SQL (a `DO` block for "create if missing"), the password is set with `\password n8n_rag` (it asks, so it's in no command line or history), and the tests run the same file and check the grants with `SET ROLE n8n_rag`, without a password. `tech-stack.md` is updated to match.
- **The client is a dependency with a fake in every test,** like the embedding model in 8.1. In Kotlin terms: an interface injected into the ViewModel, with a fake in tests, so a unit test can never call the network.
- **Background tasks** run after the response is sent. `TestClient` runs them before returning, so tests see the call.
- *Found during the build:* Alembic's `env.py` called `fileConfig()`, which switches off loggers that already exist. In tests the app is imported before the migrations run, so the n8n client's warning was never logged. `env.py` now passes `disable_existing_loggers=False`.
- The workflow is built and tested in the local n8n through its MCP server, then exported to `n8n/embed-recipes.json` in the same shape as `import-recipes.json`: no ids, no instance data, the credential named but without its secret.
- The spec folder uses today's date (25 Dec), the day it was written.
