# Tech stack

Don't add, swap or remove tools without changing this file first, with the user's agreement.

## Tools

- **Backend:** Python 3.13, FastAPI, SQLAlchemy 2, Pydantic 2 (with `email-validator` for email addresses), `pydantic-settings`, psycopg 3
- **Login:** PyJWT for tokens, `pwdlib[argon2]` for password hashes
- **Database:** PostgreSQL 17, schema owned by Alembic
- **Frontend:** React 19 with Vite, JavaScript, Tailwind CSS 4, React Router
- **Tests:** pytest with `TestClient`; Vitest and React Testing Library
- **Automation:** n8n 2.49.9, in Docker on the Mac, and on Render from step 9.2
- **AI:** `anthropic` SDK in the backend for "Ask" (step 8.1); the model comes from `ANTHROPIC_MODEL`
- **AI access:** MCP Python SDK (`mcp`) and `httpx`, a local stdio server (step 7.1)
- **UI check:** Playwright MCP (`@playwright/mcp` 0.0.88, run with `npx`), a local tool for Claude Code only, used by the `/ui-check` skill (step 6.2)
- **Deployment:** Render free plan, managed by Terraform
- **CI/CD:** GitHub Actions: tests on every pull request, deploy and health check on every merge to `main`

## Structure

```
backend/app/{main,config,database,mcp_server}.py
backend/app/{models,schemas,routers,services}/
backend/alembic/   backend/tests/   backend/requirements.txt
frontend/src/{components,pages}/   frontend/src/services/api.js
n8n/   infra/   specs/   .github/workflows/
```

- Routers stay thin and rules live in `services/`.
- `backend/app/mcp_server.py` is as thin as a router. It calls the API with `httpx`, logging in with `MCP_EMAIL` and `MCP_PASSWORD`, at `API_URL` (default `http://localhost:8000`). It runs on the Mac with `python -m app.mcp_server` and isn't deployed.
- `services/api.js` is the only frontend file that calls `fetch`. It reads `VITE_API_URL` (default `http://localhost:8000`, without `/api`) and sends the login token.
- The backend reads `../.env` if it exists, ignores variables it doesn't know, and lets real environment variables win.
- `DATABASE_URL` may start with `postgres://` or `postgresql://` (Render does this). Config rewrites both to `postgresql+psycopg://`.
- Backend tests use a separate database, `recipes_test`, on the same Postgres server. They never touch `recipes`.
- Tests never call n8n, TheMealDB, a real AI service or any other website. The AI client is replaced by a fake in tests.

## Data model

All ids are identity integers. All timestamps are `timestamptz`, default `now()`. Text columns are `text`.

- **`users`:** `id`, `email` (unique, stored in lower case, checked by a constraint), `password_hash`, `created_at`
- **`tags`:** `id`, `name` (unique)
- **`recipes`:**
  - `id`, `owner_id` → users (cascade delete; null for an imported recipe)
  - `external_id` (unique, TheMealDB's id; null for a user's recipe)
  - `title` (1–200 characters), `description` (nullable, at most 500)
  - `ingredients` and `steps` (required; one item per line)
  - `cook_minutes` (nullable, 1–1440), `servings` (nullable, 1–50), `image_url` (nullable)
  - `created_at`, `updated_at`
  - `search_vector`: a generated `tsvector` over title, description and ingredients, with a GIN index
- **`recipe_tags`:** `recipe_id` → recipes (cascade delete), `tag_id` → tags; both together are the primary key
- **`favorites`:** `user_id` → users (cascade delete), `recipe_id` → recipes (cascade delete), `created_at`; both together are the primary key

Indexes: `recipes(created_at DESC)` for the list, `recipes(owner_id)` for "My recipes", `recipe_tags(tag_id)` for the tag filter.

Relationships:
- one-to-many: a user writes many recipes
- many-to-many: recipes ↔ tags (`recipe_tags`), users ↔ recipes (`favorites`)

Tags are a fixed list, inserted by a migration: `Breakfast`, `Main`, `Starter`, `Dessert`, `Vegetarian`. A recipe has 0 to 3 tags.

## API

JSON only, under `/api`. Errors look like `{"detail": ...}`. Timestamps are UTC.

- `GET /api/health` (open): `200 {"status":"ok"}`, or `503` when the database is down
- `POST /api/auth/register` (open): body `{email, password}`, password 8–128 characters; `201 {id, email}`; `409` when the email exists
- `POST /api/auth/login` (open): body `{email, password}`; `200 {"access_token": "...", "token_type": "bearer"}`; `401` for a wrong email or password
- `GET /api/auth/me` (login): `200 {id, email}`
- `GET /api/tags` (open): `200` list of `{id, name}`
- `GET /api/recipes?tag=&q=&mine=&favorites=&limit=&offset=` (open; `mine=true` and `favorites=true` need a login): `200 {"items":[...],"total":n}`, newest first; `limit` 1–50, default 20; `q` uses the full-text search
- `GET /api/recipes/{id}` (open): `200` the recipe, or `404`
- `POST /api/recipes` (login): `201` the new recipe, owned by you
- `PUT /api/recipes/{id}` (login, own recipe): `200`; `403` for someone else's or an imported recipe
- `DELETE /api/recipes/{id}` (login, own recipe): `204`; `403` as above
- `PUT /api/recipes/{id}/favorite` (login): body `{"is_favorite": true}` or `false`; sets or removes your favorite; `200` the recipe
- `POST /api/recipes/import` (ingest key): `201` when saved, `200` when the `external_id` already exists; the body is the recipe plus `"created": true` or `false`
- `POST /api/ask` (login): body `{question}`, 3–300 characters; `200 {"answer": "..." or null, "sources": [recipes]}`

Details:
- **A recipe in an answer** has `id, title, description, ingredients, steps, cook_minutes, servings, image_url, tags, owner_id, is_mine, is_favorite, created_at, updated_at`. `tags` is a list of names. `is_mine` and `is_favorite` are for the logged-in user, and `false` without a login.
- **`POST` and `PUT /api/recipes`** take `{title, description, ingredients, steps, cook_minutes, servings, image_url, tags}`. `tags` is a list of tag names. An unknown tag gives `422`.
- **`POST /api/recipes/import`** takes `{external_id, title, ingredients, steps, image_url, tags}`. It saves with `INSERT ... ON CONFLICT (external_id) DO NOTHING`, so two runs at once can't create a duplicate.
- **`POST /api/ask`**:
  - finds at most 5 recipes with `websearch_to_tsquery` over `search_vector`, best rank first
  - gives only those to Claude, which answers in at most 4 sentences and cites them as `[1]`, `[2]`, …
  - `sources` lists the same recipes in the same order
  - with no match, `answer` says so and `sources` is empty
  - without an AI key, or when the AI call fails, `answer` is null and `sources` still lists the matches
- **`image_url`** accepts `http` or `https` only.

## Access

- **Passwords:** hashed with Argon2 (`pwdlib`). A password is never stored, logged or returned in plain text.
- **Logging in:** returns a JWT, signed with `JWT_SECRET` (HS256), with the user's id as `sub`, valid for 24 hours. It's sent as `Authorization: Bearer <token>`.
- **Errors:** a missing, wrong or expired token gives `401`. Changing someone else's recipe or an imported one gives `403`.
- **Logging out:** the frontend deletes the token. The server keeps no session, so a copied token stays valid until it expires. That's accepted for this project.
- **In the frontend:** the token is kept in `localStorage` and sent by `services/api.js`. It's deleted on `401`, and the login page is shown. The pages for writing a recipe, "My recipes", "My favorites" and "Ask" send a visitor to the login page first.
- **Ingest key:** header `X-API-Key`, compared with `INGEST_API_KEY` in constant time. Only n8n uses it.

## n8n

- `n8n/import-recipes.json` (step 5.1) has three triggers: once a day, by hand, and the webhook `POST /webhook/import-recipes`. The webhook does nothing unless the header `X-Webhook-Secret` equals `IMPORT_WEBHOOK_SECRET`.
- It calls `https://www.themealdb.com/api/json/v1/1/random.php` 3 times, turns each meal into the import body, and sends it to `POST /api/recipes/import` with the ingest key.
  - Ingredients: one line per filled `strMeasure` + `strIngredient` pair.
  - Tags from `strCategory`: Breakfast → Breakfast; Dessert → Dessert; Starter and Side → Starter; Vegetarian and Vegan → Vegetarian; everything else → Main.
- Key `1` is TheMealDB's test key, which it allows "for educational use". There are no stated rate limits.
- The workflow reads its addresses and keys from environment variables, so the exported file contains no secrets. Anyone who can edit workflows can read those variables, so n8n has one user.
- n8n 2.x blocks `$env` in nodes by default, so its container sets `N8N_BLOCK_ENV_ACCESS_IN_NODE=false` and gets `BACKEND_URL`, `INGEST_API_KEY` and `IMPORT_WEBHOOK_SECRET` from `.env`.

### On Render (step 9.2)

- It runs the same image version as a free web service and stores its data in the project's Postgres, in the schema `n8n`, because free services have no disk.
- Terraform sets a fixed `N8N_ENCRYPTION_KEY`. Without it, a restart loses the saved credentials.
- `NODE_OPTIONS=--max-old-space-size=320`, so n8n fits in the free plan's 512 MB.
- A sleeping n8n doesn't run its schedule. A GitHub Actions schedule therefore calls the webhook once a day, after waking n8n and the API, and retries on `404` while n8n registers the webhook after a start.
- Create the owner account right after the first start. Until then, anyone who opens the address can claim it.
- If the free plan turns out to be too small, n8n runs on the Mac against the live API for the demo, and the README says so.

## Deployment

- Terraform creates Postgres, the API and the static site on Render, and n8n in step 9.2. It runs by hand on the Mac, with local state.
- Render's own auto-deploy is off. On every merge to `main`, GitHub Actions:
  1. runs the tests
  2. calls the Render deploy hooks of the API and the site (stored as GitHub secrets)
  3. waits until Render reports both deploys as live
  4. checks that `GET /api/health` answers `200`, retrying while the service wakes up

  A failed step fails the workflow.
- The API's start command runs `alembic upgrade head` first.
- `JWT_SECRET` and `INGEST_API_KEY` are generated by Terraform. `ANTHROPIC_API_KEY` comes from the shell as `TF_VAR_anthropic_api_key`, never from a file in git.
- The first `terraform apply` is on Fri 1 January. A free database expires 30 days after creation, so it lasts past the exam on 20–21 January.
- Other free plan limits: a service sleeps after 15 minutes without traffic, all services share 750 hours a month, and a workspace can have one free database.

## Environment variables

`.env.example` lists them all with local values. Each is used from the step in brackets.

- `DATABASE_URL`, `CORS_ORIGINS` (1.3)
- `JWT_SECRET` (3.1)
- `INGEST_API_KEY` (5.1)
- `BACKEND_URL`, `IMPORT_WEBHOOK_SECRET`: read by n8n (5.1)
- `MCP_EMAIL`, `MCP_PASSWORD`, `API_URL` (7.1)
- `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` (8.1)
