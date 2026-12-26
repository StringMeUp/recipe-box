# Recipe Box

A shared recipe collection. Write down your own recipes, find recipes by tag or ingredient, save favorites, and ask questions like *"What can I cook with eggs in 20 minutes?"*. The answer links to the recipes it came from.

Course project for **IT 502 AI-Driven Software Engineering** at International Burch University, built step by step with spec-driven development (SDD).

> **Status:** finished. All 34 steps of the [roadmap](specs/roadmap.md) are done and merged. Every merge to `main` is tested and deployed to Render by GitHub Actions. [final-check.md](specs/2026-12-26-readme-demo-final-check/final-check.md) checks each item in the course's "Requirements and Grading" against the live app and this repository.

## For the professor

| What | Where |
|---|---|
| Live site | https://recipe-box-sam.onrender.com (free plan: the first request after a pause takes about a minute) |
| Live API | https://recipe-box-api-ahnr.onrender.com: health `/api/health`, interactive docs [`/docs`](https://recipe-box-api-ahnr.onrender.com/docs). See [Live app](#live-app) |
| Demo | The [demo script](docs/vault/Demo%20script.md): a 10-minute walk through every part |
| Database | PostgreSQL 17 + pgvector on Render, reachable only by the API, n8n Cloud and the author's IP. Tables in [Data model](#data-model), migrations in `backend/alembic/versions/`, locally `docker compose exec postgres psql -U app -d recipes` |
| n8n | Three workflows on n8n Cloud (daily import, Embed recipes, Ask agent), exported to `n8n/`. See [n8n Cloud](#n8n-cloud-step-93) and, locally, [Daily import with n8n](#daily-import-with-n8n) |
| MCP server | Remote: `https://recipe-box-api-ahnr.onrender.com/mcp`, see [Remote MCP server](#remote-mcp-server). Local over stdio: [MCP server](#mcp-server) |
| Ask (RAG) | Log in on the live site → "Ask". See [How it works](#how-it-works) |
| Run it locally | [Run it locally](#run-it-locally); everything at once with [`run.sh`](#everything-at-once) |
| Tests | [Tests](#tests): `pytest` and `npm test`, run by CI on every pull request |
| Infrastructure | Terraform in `infra/`, see [Deploy to Render](#deploy-to-render); CI/CD in `.github/workflows/ci.yml` |
| Process | [specs/](specs/) (constitution plus one spec folder per step), the [pull requests](https://github.com/StringMeUp/recipe-box/pulls?q=is%3Apr+is%3Amerged), and the project notes in [docs/vault](docs/vault/Home.md) |

## Contents

- [For the professor](#for-the-professor)
- [Features](#features)
- [How it works](#how-it-works)
- [Tech stack](#tech-stack)
- [Data model](#data-model)
- [Repository layout](#repository-layout)
- [Run it locally](#run-it-locally)
- [Tests](#tests)
- [UI check](#ui-check)
- [MCP server](#mcp-server)
- [Obsidian notes](#obsidian-notes)
- [Live app](#live-app)
- [Deploy to Render](#deploy-to-render)
- [How this project is built](#how-this-project-is-built)
- [Roadmap](#roadmap)

## Features

- **Accounts:** register, log in and log out. Anyone can read recipes. Writing, favorites and "Ask" need a login. Login and register allow 10 tries a minute from one address.
- **Recipes:** a card grid, newest first, and a page per recipe with ingredients and steps, and, when the recipe has them, its YouTube video, played at the top of the page, and a link to the original recipe. Cards with a video have a "▶ Video" badge.
- **Your own recipes:** create a recipe, edit it and delete it. Only you can change your recipes.
- **Filters:** by tag, by text (title, description and ingredients), "My recipes", "My favorites", and "Load more".
- **Favorites:** a heart on every recipe.
- **Daily import:** an n8n workflow adds 3 random recipes from [TheMealDB](https://www.themealdb.com) every day, with their video and source link when TheMealDB has them.
- **Ask:** a short answer from Claude, written only from the matching recipes, with links to them. Recipes are found by meaning as well as by words. When the AI part is down, you still get the recipes a keyword search finds. Each user can ask 20 questions an hour.
- **MCP server:** an AI assistant such as Claude Code can search recipes, read one and add one.

## How it works

```
 Browser (React) ──HTTP + login token──▶ FastAPI backend ──SQL──▶ PostgreSQL + pgvector
                                         (embedding model)              ▲
                                           │         ▲                  │
                         webhooks + secret │         │ ingest key       │ SQL as n8n_rag
                                           ▼         │                  │
 n8n: daily import · Embed recipes · Ask agent ──────┴──────────────────┘
        └── TheMealDB                  └── Claude
 MCP server (on your Mac) ──HTTP + login──▶ FastAPI backend
 Claude Code ──MCP over HTTP + token──▶ /mcp (in the same API)
```

- **The backend owns every rule** for users and recipes: validation, who may change what, and duplicate checks. The React app and the MCP server only call the API. n8n imports recipes through the API, and runs the RAG pipeline: it reads recipes and writes only their embeddings, as a database role allowed nothing more.
- **Login:** the backend returns a JWT after login. The React app keeps it and sends it with every request. Passwords are stored as Argon2 hashes.
- **Daily import:** n8n fetches 3 random recipes from TheMealDB and sends them to `POST /api/recipes/import` with a secret key. A recipe that's already there is skipped, so running the import twice is safe. The backend drops step lines that are only a number ("1", "STEP 2"), which TheMealDB sometimes writes on their own line (step 10.3).
- **Embeddings:** the backend turns text into vectors with an open-source model, nomic-embed-text v1.5 (768 numbers per text, run in the backend with `fastembed`). After a recipe is saved, the backend clears its old vector and pokes n8n's "Embed recipes" workflow, which fetches the vectors from the backend and stores them in Postgres with pgvector. If n8n is down, the recipe is still saved and the workflow's hourly run catches up.
- **Ask (hybrid RAG):** the backend passes the question to n8n's "Ask agent" workflow. An AI agent with Claude has one tool: a fixed SQL query that combines vector search (meaning) and full-text search (words) with Reciprocal Rank Fusion and returns the best 5 recipes. Claude answers only from those, in at most 4 sentences, citing them as `[1]`, `[2]`, … The backend returns the answer and those recipes. If n8n is down or asleep, it returns the recipes from its own keyword search without an answer.

The full API, with every endpoint and its rules, is in [specs/tech-stack.md](specs/tech-stack.md#api).

## Tech stack

- **Backend:** Python 3.13, FastAPI, SQLAlchemy 2, Pydantic 2, Alembic for migrations
- **Database:** PostgreSQL 17 with pgvector
- **Frontend:** React 19, Vite, Tailwind CSS 4, React Router, the self-hosted font Plus Jakarta Sans; colours and shared styles in `frontend/src/index.css`
- **Login:** JWT (PyJWT), Argon2 password hashes (`pwdlib`)
- **Tests:** pytest, Vitest and React Testing Library; a UI check by Claude Code with Playwright MCP
- **Automation:** n8n
- **AI:** embeddings with nomic-embed-text v1.5 through `fastembed` in the backend; Claude (Haiku 5.5) in an n8n AI Agent node; an MCP server built with the MCP Python SDK
- **Hosting:** Render free plan, created with Terraform
- **CI/CD:** GitHub Actions: tests on every pull request, deploy and health check on every merge to `main`

Why these: the course uses Python, React and PostgreSQL. Render was picked because one free plan hosts the database, the API, the static site and n8n, and it has a Terraform provider and deploy hooks that GitHub Actions can call.

## Data model

Five tables:

- **`users`:** email (unique, lower case) and password hash
- **`recipes`:** title, description, ingredients, steps, cooking time, servings, image URL, YouTube video and original recipe URL (both optional), and the owner (empty for imported recipes)
- **`tags`:** a fixed list: Breakfast, Main, Starter, Dessert, Vegetarian
- **`recipe_tags`:** which recipe has which tags
- **`favorites`:** which user saved which recipe

```
users 1 ──── * recipes * ──── * tags         (through recipe_tags)
users * ──── * recipes                        (through favorites)
```

- **One-to-many:** a user writes many recipes.
- **Many-to-many:** recipes ↔ tags, and users ↔ recipes as favorites.

All columns, constraints and indexes are in [specs/tech-stack.md](specs/tech-stack.md#data-model).

## Repository layout

```
backend/     FastAPI app, Alembic migrations and pytest tests
frontend/    React app and Vitest tests                             (from step 1.4)
n8n/         the exported workflows: import (5.1), embed (8.2), ask (8.3); n8n's database role (8.2)
infra/       Terraform for Render                                   (step 9.2)
specs/       mission, tech stack, roadmap, and one folder per step
docs/vault/  Obsidian vault with short project notes                (step 10.4)
.github/     CI workflow (tests, and the deploy after a merge) and the deploy script (step 9.5)
CLAUDE.md    rules for the coding agent
```

## Run it locally

You'll need Docker (Docker Desktop, or Colima on a Mac), Python 3.13 and Node 24. Every setting comes from one `.env` file:

```bash
cp .env.example .env
```

`.env` is never committed. `.env.example` lists every variable, with local values only.

### Local services: Postgres and n8n

```bash
docker compose up -d --wait   # returns once both services are healthy
docker compose ps             # both show "healthy"
```

- **Postgres 17 with pgvector** (image `pgvector/pgvector:0.8.7-pg17-trixie`) on `localhost:5432`: user `app`, password `app`, database `recipes`. Backend tests use a second database, `recipes_test`, on the same server.

If you ran Postgres before step 8.1 (image `postgres:17`), `docker compose up -d --wait` replaces the container and keeps the data: the volume is the same, and both images are Postgres 17 on Debian 13.
- **n8n** on http://localhost:5678. On the first visit, create the owner account. Recipe Box's n8n has one user.

#### n8n's credentials and the backend address (step 9.3)

The workflows read nothing from `.env` (n8n Cloud doesn't allow that, and the local n8n works the same way). Once, in n8n *Overview* → *Create* → *Credential* → **Header Auth**, create these four, with exactly these titles (click the title at the top to rename it). The workflows find them by title:

| Credential title | Name (the header) | Value |
|---|---|---|
| `Recipe Box ingest key` | `X-API-Key` | `INGEST_API_KEY` from `.env` |
| `Import webhook secret` | `X-Webhook-Secret` | `IMPORT_WEBHOOK_SECRET` from `.env` |
| `Embed webhook secret` | `X-Webhook-Secret` | `EMBED_WEBHOOK_SECRET` from `.env` |
| `Ask webhook secret` | `X-Webhook-Secret` | `ASK_WEBHOOK_SECRET` from `.env` |

The backend reads the same values from `.env`, so after changing one, change it in both places and restart the backend. Each Webhook node checks its secret itself and answers `403` to a wrong or missing one.

The exported files call the **live** API (`https://recipe-box-api-ahnr.onrender.com`). After importing a workflow locally, open its one backend node (*Send to backend*, *Get vectors* or *Embed question*), set the URL's start to `http://host.docker.internal:8000` (keep the path, such as `/api/embeddings`), and save. That node retries 3 times, 5 seconds apart, waits up to 120 seconds and sends `Accept: application/json`, because the free live API needs about a minute to wake up, and Render only waits for it when the request asks for JSON (otherwise it answers at once with a `503` loading page).

Both ports listen on `localhost` only. To open a database shell:

```bash
docker compose exec postgres psql -U app -d recipes
```

Stop and reset:

```bash
docker compose down      # stops the services, keeps the data
docker compose down -v   # also deletes the data, including n8n's owner account
```

`docker-compose.yml` fixes the project name to `recipe-box`, so a second clone on the same machine would use the same containers and data, and its `down -v` would delete them. For a separate copy, add `-p <another-name>` to every `docker compose` command there.

`recipes_test` is created by `docker/postgres/init/01-create-test-db.sql`, which Postgres runs only on the first start of an empty volume. If it's missing, run `docker compose down -v` once.

With Colima, keep the repository inside your home folder. Colima shares only that folder with Docker, so from anywhere else (such as `/tmp`) the init script isn't seen and `recipes_test` isn't created.

If `docker compose` says *unknown command* after installing Compose with Homebrew, register the plugin, as `brew info docker-compose` describes: add `"cliPluginsExtraDirs": ["/opt/homebrew/lib/docker/cli-plugins"]` to `~/.docker/config.json`.

### Backend

With Postgres running (above):

```bash
cd backend
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m scripts.download_model   # once: the embedding model, about 130 MB, into backend/.models/
alembic upgrade head
uvicorn app.main:app --reload   # http://localhost:8000
```

```bash
curl http://localhost:8000/api/health   # {"status":"ok"}
```

`alembic upgrade head` creates the tables in `recipes` from the migrations in `backend/alembic/versions/`, including the five tags. Run it again after pulling a change that adds a migration. `alembic downgrade base` removes them all. Run `pip install -r requirements.txt` again after pulling a change to `requirements.txt`.

The backend refuses to start without `JWT_SECRET`, which signs login tokens, or `INGEST_API_KEY`, which n8n sends to import recipes. `.env.example` has local values; use at least 32 characters for `JWT_SECRET`.

Try the login API (http://localhost:8000/docs shows the same endpoints, with an "Authorize" button for the token):

```bash
curl -X POST localhost:8000/api/auth/register -H 'Content-Type: application/json' \
  -d '{"email": "ana@example.com", "password": "correct horse"}'          # 201 {"id":1,"email":"ana@example.com"}
TOKEN=$(curl -s -X POST localhost:8000/api/auth/login -H 'Content-Type: application/json' \
  -d '{"email": "ana@example.com", "password": "correct horse"}' | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
curl localhost:8000/api/auth/me -H "Authorization: Bearer $TOKEN"        # 200 {"id":1,"email":"ana@example.com"}
curl -i localhost:8000/api/auth/me                                       # 401
```

Then write a recipe with that token and read it back. Anyone can read; only the owner can change or delete it:

```bash
curl -X POST localhost:8000/api/recipes -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"title": "Pancakes", "ingredients": "200 g flour\n2 eggs", "steps": "Mix\nFry", "cook_minutes": 20, "tags": ["Breakfast"]}'   # 201, the recipe with its id
curl localhost:8000/api/recipes            # 200 {"items":[...],"total":1}, newest first
curl 'localhost:8000/api/recipes?tag=Breakfast&q=eggs&limit=10'   # filters combine; total counts all matches
curl 'localhost:8000/api/recipes?mine=true' -H "Authorization: Bearer $TOKEN"   # only your recipes (401 without a login)
curl localhost:8000/api/recipes/1          # 200 the recipe (use the id from above)
curl -X PUT localhost:8000/api/recipes/1/favorite -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"is_favorite": true}'                # 200 the recipe with "is_favorite": true; false removes it
curl 'localhost:8000/api/recipes?favorites=true' -H "Authorization: Bearer $TOKEN"   # only your favorites
curl localhost:8000/api/tags               # 200 [{"id":1,"name":"Breakfast"}, ...] the five tags
curl -i -X DELETE localhost:8000/api/recipes/1 -H "Authorization: Bearer $TOKEN"   # 204
```

A recipe may have a YouTube video and a link to the page it came from, both optional: `"video_url"` takes only `https://www.youtube.com/watch?v=<id>`, the same without `www.`, or `https://youtu.be/<id>` (any other link gives `422`), and `"source_url"` any `http` or `https` address. The recipe page plays the video through `youtube-nocookie.com`, which sets no cookie until you press play. `PUT` replaces the whole recipe, so leaving the links out removes them.

Import a recipe the way n8n does, with the ingest key from `.env` instead of a login. An imported recipe belongs to no one, so nobody can change or delete it. Sending the same `external_id` again changes nothing:

```bash
curl -i -X POST localhost:8000/api/recipes/import -H 'X-API-Key: local-ingest-key' -H 'Content-Type: application/json' \
  -d '{"external_id": "52772", "title": "Teriyaki Chicken Casserole", "ingredients": "3/4 cup soy sauce\n2 chicken breasts", "steps": "Bake 35 minutes", "image_url": "https://www.themealdb.com/images/media/meals/wvpsxx1468256321.jpg", "tags": ["Main"]}'
                                            # 201, the recipe with "owner_id": null and "created": true
                                            # the same again: 200, the stored recipe with "created": false
                                            # a wrong or missing X-API-Key: 401
```

The import also takes `"video_url"` and `"source_url"`. A video link that isn't a YouTube video is saved as `null` instead of refusing the recipe, because n8n can't fix it.

### Embeddings

n8n turns recipes and questions into vectors through `POST /api/embeddings`, with the same ingest key. The backend runs the open-source model nomic-embed-text v1.5 itself (with `fastembed`) and puts Nomic's prefix before each text: `search_document: ` for `"kind": "document"`, `search_query: ` for `"kind": "query"`. It loads the model from `backend/.models/` on the first call (a few seconds) and keeps it; it never downloads it while answering. Without `python -m scripts.download_model` (above), the endpoint answers `503`.

```bash
curl -X POST localhost:8000/api/embeddings -H 'X-API-Key: local-ingest-key' -H 'Content-Type: application/json' \
  -d '{"texts": ["Title: Pancakes\nIngredients: flour, eggs, milk"], "kind": "document"}'
                                            # 200 {"embeddings": [[0.01, -0.04, ... 768 numbers]]}
                                            # 1–16 texts of 1–8000 characters; otherwise 422
                                            # a wrong or missing X-API-Key: 401
```

Postgres stores the vectors in `recipes.embedding` (`vector(768)`, from pgvector), with an HNSW index for cosine distance. n8n's "Embed recipes" workflow fills it (below).

**Memory check.** Render's free plan gives the API 512 MB. `python -m scripts.memory_check` (in `backend/`, with Docker and the backend running) builds a throwaway Linux image of the backend, runs it with 512 MB and no swap, embeds 50 recipes from your local API in batches of 5 and 10 questions, and passes if the container isn't killed and peaks at 400 MB or less. It needs at least 50 recipes, so run the import a few times first. Result in step 8.1: **361 MB** peak (the backend process alone: 411 MB, which also counts the model file it shares with the file cache). That needed three settings in `app/services/embeddings.py`: one thread, no memory pool kept by onnxruntime, and at most 512 tokens computed at once. Without them the peak was 448 MB. The check ran on ARM Linux (Docker on a Mac); Render is x86, so its numbers will be close but not identical.

### Embed recipes with n8n

`n8n/embed-recipes.json` gives every recipe without a vector its vector. It reads up to 200 such recipes, takes them 10 at a time, builds one text per recipe (title, description, ingredients, tags and cooking time), gets the vectors from `POST /api/embeddings`, and saves each one, unless the recipe was edited in the meantime. It runs every hour, by hand, and when the backend calls its webhook: after a recipe is created, edited or imported, the backend clears the old vector and pokes the workflow in the background. If n8n is down, the recipe is saved anyway and the next run catches up.

n8n logs in to Postgres as its own role, `n8n_rag`, which may read recipes and their tags and write only the `embedding` column: nothing on users, no deletes. One-time setup, with Postgres running and the migrations applied:

1. **The role:** `docker compose exec -T postgres psql -U app -d recipes < n8n/rag-role.sql`, then `docker compose exec postgres psql -U app -d recipes -c '\password n8n_rag'`, which asks for a password of your choice. Running the script again is safe.
2. **`.env`:** add `N8N_URL=http://localhost:5678` and an `EMBED_WEBHOOK_SECRET` (see `.env.example`), restart the backend, and put the same secret into n8n's `Embed webhook secret` credential (see "n8n's credentials" above).
3. **The credential:** in n8n, *Overview* → *Create* → *Credential* → *Postgres*, named exactly `Recipe Box DB (n8n_rag)`: host `postgres`, port `5432`, database `recipes`, user `n8n_rag`, the password from step 1, SSL off.
4. **The workflow:** *Import from File…* → `n8n/embed-recipes.json`, point *Get vectors* at `http://host.docker.internal:8000` (above) → *Save*. n8n picks the credentials by their names; if a node shows a warning, choose its credential in it.
5. **Run by hand:** *Execute workflow*. Then every recipe has a vector:

```bash
docker compose exec postgres psql -U app -d recipes -c 'SELECT count(*), count(embedding) FROM recipes'   # both numbers equal
```

6. **Publish** the workflow, so the hourly run and the webhook work:

```bash
curl -i -X POST localhost:5678/webhook/embed-recipes -H 'X-Webhook-Secret: <EMBED_WEBHOOK_SECRET from .env>'
                                            # 202 {"started":true}; a wrong or missing secret: 403
```

### Ask agent with n8n

`n8n/ask-agent.json` answers a question from the recipes. Its webhook takes `{"question": "..."}`, checks `X-Webhook-Secret`, gets the question's vector from `POST /api/embeddings`, and hands the question to an **AI Agent** node with Claude Haiku 5.5. The agent has one tool, `search_recipes`: a fixed SQL query (run as `n8n_rag`) that finds recipes by meaning (pgvector, cosine similarity at least 0.55, best 20) and by words (full-text search, any word, best 20), merges both lists with Reciprocal Rank Fusion and returns the top 5. The question and its vector are filled into the query by n8n, so the model can only decide to search, never what SQL runs. Claude answers from those recipes in at most 4 sentences, citing them as `[1]`, `[2]`, …, and a Code node takes `recipe_ids` from the search result, not from Claude's text. The answer is `{"answer": "...", "recipe_ids": [...]}`; `POST /api/ask` and the app's Ask page use it (below, under Frontend).

One-time setup, after "Embed recipes" above (the role and the database credential are the same):

1. **`.env`:** an `ASK_WEBHOOK_SECRET` (see `.env.example`), restart the backend, and put the same secret into n8n's `Ask webhook secret` credential.
2. **The Claude credential:** with a Claude API key from platform.claude.com (it needs a little prepaid credit; a question costs well under a cent), in n8n *Overview* → *Create* → *Credential* → *Anthropic*, paste the key and name the credential exactly `Anthropic`. The key goes only into n8n, never into `.env` or the repository.
3. **The workflow:** *Import from File…* → `n8n/ask-agent.json`, point *Embed question* at `http://host.docker.internal:8000` → *Save* → *Publish*. n8n picks the credentials by name.
4. **Try it**, with the backend running:

```bash
curl -X POST localhost:5678/webhook/ask -H 'X-Webhook-Secret: <ASK_WEBHOOK_SECRET from .env>' \
     -H 'Content-Type: application/json' -d '{"question": "spicy curry with coconut milk"}'
# 200 {"answer":"The best match is the Jamaican Curry Shrimp … [3]. …","recipe_ids":[…]}
# a question with no match: an answer saying so and "recipe_ids": []; a wrong or missing secret: 403
```

**How well the search works.** `backend/scripts/` holds a fixed test set: the 52 imported recipes plus 6 written for it (such as a no-bake cheesecake), and 11 questions with the recipes each should find, one of them off-topic. `python -m scripts.compare_search` (in `backend/`, with the model downloaded) loads them into `recipes_test`, embeds them, asks each question three ways and rolls everything back. It reads the hybrid query from `n8n/ask-agent.json`, so it measures the query the workflow runs. Result in step 8.3, expected recipes in the top 5:

| | keyword only | vector only | hybrid |
|---|---|---|---|
| found (of 18), plus the off-topic question left empty | 13 + 1 | 14 + 1 | 14 + 1 |

Hybrid ties vector-only on this small set and beats keywords: "something sweet without an oven" finds the no-bake cheesecake only by meaning, while keyword search gets distracted by "sweet potatoes". Two questions miss in all three ways ("Christmas baking" doesn't find the mince pies, and "eggs in 20 minutes" misses the bread omelette, which has no cooking time). The similarity minimum (0.55) comes from the same run: the off-topic question's best recipe scored 0.52, and every cooking question's best scored above 0.61.

### Daily import with n8n

The workflow in `n8n/import-recipes.json` fetches 3 random meals from TheMealDB and sends each one to `POST /api/recipes/import`. The ingest key and the webhook secret come from n8n's credentials `Recipe Box ingest key` and `Import webhook secret` (see "n8n's credentials" above), so the file holds no key.

With the backend running (above) and n8n open at http://localhost:5678:

1. **Import:** *Create workflow* → the `…` menu → *Import from File…* → `n8n/import-recipes.json`, point *Send to backend* at `http://host.docker.internal:8000` → *Save*.
2. **Run by hand:** *Execute workflow*. Every node turns green, and http://localhost:8000/api/recipes lists 3 new recipes with `"owner_id": null`. A second run adds up to 3 more. A meal that's already there comes back with `"created": false` and isn't added again.
3. **Every day:** *Publish* the workflow. It then runs every day at 06:00 (Europe/Sarajevo), as long as n8n is running.
4. **Webhook:** once the workflow is published, a caller that sends the secret from `.env` starts an import:

```bash
curl -X POST localhost:5678/webhook/import-recipes -H 'X-Webhook-Secret: local-webhook-secret'
                                            # 200 {"imported":3,"skipped":0,"titles":[...]}
                                            # a wrong or missing secret: 403, nothing imported
```

The same steps also work from the command line: `docker compose cp n8n/import-recipes.json n8n:/tmp/` and then `docker compose exec n8n n8n import:workflow --input=/tmp/import-recipes.json`.

The workflow maps TheMealDB's `strYoutube` to `video_url` and `strSource` to `source_url`. Before saving, it asks YouTube's oEmbed endpoint whether the video may be played on other websites and drops it if not (some owners turn that off), so the recipe page never shows a video that won't play. After pulling a new version of the file, import it into the workflow again (*Import from File…* replaces the canvas), set the backend address again, and publish it.

**Starting over with fresh recipes** (step 10.2, after `alembic upgrade head`): delete every recipe, then import until there are at least 50 (the list shows 12 at a time). Deleting also removes their tags, favorites and vectors; users stay. Each call adds up to 3 meals, and TheMealDB sometimes repeats one, so the loop counts recipes rather than calls (at most 30 calls):

```bash
docker compose exec postgres psql -U app -d recipes -c 'DELETE FROM recipes;'
for i in $(seq 30); do
  total=$(curl -s 'localhost:8000/api/recipes?limit=1' | python3 -c 'import json,sys; print(json.load(sys.stdin)["total"])')
  [ "$total" -ge 50 ] && break
  curl -s -X POST localhost:5678/webhook/import-recipes -H 'X-Webhook-Secret: local-webhook-secret'; echo
done
```

"Embed recipes" (above) gives the new recipes their vectors: the backend pokes it after each import, and its hourly run catches anything missed.

### Frontend

With the backend running (above):

```bash
cd frontend
npm install
npm run dev   # http://localhost:5173
```

The home page is the recipe list, newest first, 12 at a time with "Load more". If it's empty, run the n8n workflow by hand (above) to import some recipes.

- The tag chips and the search box narrow the list. The search runs by itself 300 ms after you stop typing (or at once on Enter), over title, description and ingredients; emptying the box, or its ✕ button, shows every recipe again. Both go into the address, for example http://localhost:5173/?tag=Dessert&q=chocolate, so a reload or a shared link keeps them. A search adds one entry to the browser history, not one per letter.
- While the list loads it shows grey placeholder cards; above the grid is the number of recipes found. When nothing matches, "Clear filters" removes the tag and the search.
- A card opens the recipe page at `/recipes/<id>`, with the ingredients beside the numbered steps on a wide screen. "Back to recipes" returns to the list it was opened from, filters included. An unknown id shows "Recipe not found".
- When the API can't be reached, the list shows "Could not reach the server.".

The header has "Log in" and "Register". Register at http://localhost:5173/register: a new account is logged in at once and the header shows its email. "Log out" deletes the login token from the browser's `localStorage` (DevTools → Application → Local Storage, key `token`). When the API answers `401` to a request with a token, for example after the token's 24 hours, the token is deleted and the login page is shown.

Logged in, the header also has "Ask", "My recipes", "My favorites" and "New recipe", and marks the page you're on. On a phone the links sit behind the menu button (☰) at the top right:

- **New recipe** (`/recipes/new`): one form with title, description, image URL, cooking minutes, servings, ingredients and steps (one per line), and up to 3 tags. Save checks the same rules as the API and shows each problem under its field; after saving, the new recipe's page opens.
- **Edit and Delete** appear on the page of your own recipe. Edit (`/recipes/<id>/edit`) opens the same form, filled in; for someone else's or an imported recipe it says "You can only edit your own recipes.". Delete asks "Delete this recipe?" in place; "Yes, delete" removes it and opens "My recipes".
- **The heart** on every card and on the recipe page saves or removes a favorite. A visitor who clicks it goes to the login page first.
- **My recipes** (`/my-recipes`) and **My favorites** (`/favorites`) are the same list as the home page, with tags, search and "Load more", but only your recipes or your favorites. A recipe unfavorited there disappears at the next load.
- **Ask** (`/ask`): type a question (3–300 characters), for example "spicy curry with coconut milk", and press "Ask", or click one of the example questions under the box. While n8n and Claude work (a few seconds) the button says "Thinking…". The answer cites recipes as `[1]`, `[2]`, …, each a link to that recipe, and the recipes follow as numbered cards. Their heading says what they are: **Sources** when the answer cites at least one, **Closest recipes** when it cites none (the agent found nothing that really fits), and **Recipes matching your words** when the AI answer isn't available. To see that last case, stop n8n (`docker compose stop n8n`) and ask again: the backend answers at once from its own keyword search. `docker compose start n8n` brings the answer back. Behind it is `POST /api/ask`, which calls the "Ask agent" webhook with `ASK_WEBHOOK_SECRET` from `.env` and waits up to 30 seconds.

These pages send a visitor to the login page, and back to the page after logging in.

### Everything at once

After the one-time setup above, `.claude/skills/run-app/scripts/run.sh` starts Postgres and n8n, applies the migrations, and runs the backend and the frontend together. Ctrl+C stops the backend and the frontend; `docker compose stop` stops Docker. In Claude Code, `/run-app` does the same in the background and waits until both answer.

## Tests

```bash
cd backend
source .venv/bin/activate
pytest
```

```bash
cd frontend
npm test
```

Backend tests use their own database, `recipes_test`. At the start of every run they migrate it down to empty and back up to the newest migration, so you don't run `alembic` for it yourself; each test's rows are rolled back afterward. They never call n8n, TheMealDB or a real AI service, and never download the embedding model: the embedding tests use a fake model, and every test gets a fake n8n client that only counts calls. The role tests run `n8n/rag-role.sql` on `recipes_test` and check what `n8n_rag` may do with `SET ROLE`, so they need no password. The hybrid search tests run the query from `n8n/ask-agent.json` as `n8n_rag`, with small hand-made vectors whose similarities are known exactly. The MCP tests call each tool through the MCP SDK's in-memory client, with the server's `httpx` client swapped for one that calls the test app in process; the remote MCP tests use the SDK's real HTTP client against `/mcp` the same way, so no server or port is needed. GitHub Actions (`.github/workflows/ci.yml`) runs on every pull request and every push to `main`, on GitHub's machines, not yours. The backend job runs `pytest` against a fresh Postgres 17 with pgvector that holds only `recipes_test`; the frontend job runs `npm test` and `npm run build`; the scripts job runs `shellcheck` and `.github/scripts/deploy_test.sh`, which tests the deploy script with a fake `curl`. The result shows on the pull request as a green tick or a red cross. After a merge to `main`, a fourth job deploys (see "Deploy to Render").

### Secret scan

`.gitleaks.toml` keeps [gitleaks](https://github.com/gitleaks/gitleaks)' default rules and allows only two known harmless patterns: the local example values from `.env.example` (`local-…`) and `$TOKEN` in the README's examples. Scan the git history (it never reads git-ignored files such as `.env`, `terraform.tfvars` or the state):

```bash
docker run --rm -v "$PWD":/repo zricethezav/gitleaks:latest git /repo --config /repo/.gitleaks.toml   # no leaks found
```

## UI check

Before every hand-over that touches the app, Claude Code runs `/ui-check` (`.claude/skills/ui-check/SKILL.md`). It starts the app if needed, then drives a visible Chromium window, so you can watch it, through Playwright MCP (`.mcp.json`, `@playwright/mcp` pinned to 0.0.88): it opens every page, registers a throwaway `ui-check-…@example.com` user, logs in and out, tries the step's new flow, reads console errors and failed requests, and takes desktop (1280×800) and phone (390×844) screenshots into `.playwright-mcp/` (git-ignored). It reports each page as ok or broken and changes no code.

It needs Node (for `npx`) and the one-time setup from [Run it locally](#run-it-locally). Once per machine, install its browser with `npx -y @playwright/mcp@0.0.88 install-browser chromium`. The first time, approve the project's `playwright` MCP server when Claude Code asks, or with `/mcp`. Then type `/ui-check` in Claude Code.

## MCP server

`backend/app/mcp_server.py` lets an AI assistant such as Claude Code use Recipe Box. It runs on your Mac over stdio (the assistant starts it; no port is opened), and the API also serves the same tools over HTTP at `/mcp` (see [Remote MCP server](#remote-mcp-server)). Either way the tools call the API with `httpx`, so the backend's rules apply to them like to the React app. It has three tools:

- `search_recipes(query, tag, limit)`: matching recipes, newest first, as short items (`id`, `title`, `description`, `cook_minutes`, `tags`) plus the total
- `get_recipe(recipe_id)`: one recipe with its ingredients and steps
- `add_recipe(title, ingredients, steps, description, cook_minutes, servings, image_url, tags)`: saves a recipe owned by the MCP user; ingredients and steps have one item per line

Searching and reading need no login. `add_recipe` logs in as `MCP_EMAIL` with `MCP_PASSWORD` on each call. A refused call (a wrong login, a field that breaks a rule, the API not running) comes back as an error message the assistant can read.

**Set it up once**, with the backend running ([Backend](#backend)) and its `.venv` created:

1. Register a user for the MCP server, in the app or with `curl`:
   ```bash
   curl -X POST http://localhost:8000/api/auth/register \
     -H "Content-Type: application/json" \
     -d '{"email": "mcp@example.com", "password": "choose-a-password"}'
   ```
2. Put that email and password in `.env` as `MCP_EMAIL` and `MCP_PASSWORD`. `API_URL` stays `http://localhost:8000`.
3. Start Claude Code in this folder. `.mcp.json` starts the server as `backend/.venv/bin/python -m app.mcp_server`. Approve the project's `recipe-box` MCP server when Claude Code asks, or with `/mcp`.

Then ask, for example, *"Find a dessert in Recipe Box"* or *"Add my grandmother's lentil soup to Recipe Box"*. Recipes added this way show under "My recipes" when you log in as the MCP user.

To start it by hand, for example for another MCP client: `cd backend && source .venv/bin/activate && python -m app.mcp_server`. It then waits for MCP messages on stdin.

### Remote MCP server

The live API serves the same three tools over streamable HTTP at **`https://recipe-box-api-ahnr.onrender.com/mcp`** (locally `http://localhost:8000/mcp`), so an assistant can use the live app without cloning the repository. There the tools call the API inside the same process, through the same routers and rules. It's stateless: each request stands alone, so a sleeping or restarted free service loses nothing.

- **Searching and reading** need no login.
- **`add_recipe`** needs your login token, sent as `Authorization: Bearer <token>`. The tool passes it on to `POST /api/recipes`, and the API checks it like any other request; the recipe is yours and shows under "My recipes". Without a token the tool answers "Log in: send Authorization: Bearer <token>". A token is valid for 24 hours.
- Requests addressed to another host name are refused with `421` (the MCP SDK's DNS-rebinding check).

**Use it from Claude Code:** `.mcp.json` has a `recipe-box-live` entry that sends `Bearer $RECIPE_BOX_TOKEN` from your shell. To add recipes, log in once a day and export the token before starting Claude Code (`read -s` keeps the password out of your shell history):

```bash
read -s PW && export RECIPE_BOX_TOKEN=$(curl -s -X POST https://recipe-box-api-ahnr.onrender.com/api/auth/login \
  -H "Content-Type: application/json" -H "Accept: application/json" \
  -d "{\"email\": \"you@example.com\", \"password\": \"$PW\"}" | python3 -c 'import sys,json; print(json.load(sys.stdin)["access_token"])'); unset PW
```

Then start Claude Code in this folder, approve `recipe-box-live` with `/mcp`, and ask, for example, *"Search the live Recipe Box for a dessert"*. Without the variable, searching and reading still work. Without the repository: `claude mcp add --transport http recipe-box-live https://recipe-box-api-ahnr.onrender.com/mcp --header "Authorization: Bearer <token>"`. The first request after a pause takes about a minute while the free service wakes up.

## Obsidian notes

`docs/vault/` is an [Obsidian](https://obsidian.md) vault, a plain folder of Markdown notes, with the project in short: one note per finished step, the important decisions and their reasons, every change to the plan, and a draft of the demo script. Start at [docs/vault/Home.md](docs/vault/Home.md). `specs/` stays the source of truth.

- **Read it:** on GitHub, or in Obsidian with *Open folder as vault* → `docs/vault`. Obsidian's own settings (`docs/vault/.obsidian/`) are git-ignored.
- **How Claude Code writes it:** `.mcp.json` has an `obsidian` entry that starts [MCPVault](https://github.com/bitbonsai/mcpvault), a third-party MCP server pinned to 0.20.0, as `npx -y @bitbonsai/mcpvault@0.20.0 docs/vault`. It reads, writes and searches the vault's files directly, so Obsidian doesn't need to be installed or running, and it refuses paths outside the vault. It needs Node 22.12 or later. Approve `obsidian` with `/mcp` the first time, then ask, for example, *"Read the note on step 9.6"* or *"Add a decision note about …"*. Each step adds its own step note.

## Live app

- **Site:** https://recipe-box-sam.onrender.com
- **API:** https://recipe-box-api-ahnr.onrender.com (health: `/api/health`, docs: `/docs`)

Both run on Render's free plan, which sleeps after 15 minutes without traffic: the first request after a pause takes about a minute. The workflows run on n8n Cloud (https://recipeboxsam.app.n8n.cloud): it imports 3 recipes every day at 06:00, embeds new and edited recipes, and answers "Ask" with sources. When n8n Cloud is unavailable, "Ask" shows keyword results without an answer.

**Rate limits (step 9.4):** login and register each allow 10 requests a minute from one address, and "Ask" 20 questions an hour per user. Past that, the API answers `429` with a `Retry-After` header and the page shows "Too many tries. Please wait a minute and try again." or "You've asked a lot of questions. Please try again later." The counts live in the API's memory, so a restart (or the free plan falling asleep) resets them. To see it locally, with the backend running:

```bash
for i in $(seq 11); do curl -s -o /dev/null -w '%{http_code} ' -X POST localhost:8000/api/auth/login -H 'Content-Type: application/json' -d '{"email":"x@example.com","password":"wrongpass"}'; done
# 401 401 401 401 401 401 401 401 401 401 429
```

## Deploy to Render

Terraform in `infra/` creates the database, the API and the static site on Render's free plan, in Frankfurt (step 9.2). The app's secrets (`JWT_SECRET`, `INGEST_API_KEY` and the embed and ask webhook secrets) come from `infra/terraform.tfvars`, which git ignores; you make them yourself and keep them in a password manager. Terraform generated them until 26 Dec, when they were rotated (see "Rotating secrets" below). Render's own auto-deploy is off. GitHub Actions deploys instead (step 9.5), so nothing untested goes live.

### Deploys from CI (step 9.5)

On every merge to `main`, after the backend, frontend and scripts jobs pass, the `deploy` job in `.github/workflows/ci.yml` runs `.github/scripts/deploy.sh`:

1. It calls the API's and the site's Render deploy hooks with `&ref=<commit>`, so Render builds exactly the commit that was tested.
2. It asks Render's API every 15 seconds until both deploys are `live` (up to 20 minutes). A failed or cancelled deploy fails the job; Render keeps the last live version running.
3. It calls `GET /api/health` until it answers `200` (up to 5 minutes, while the free API wakes up).

Pull requests are only tested, never deployed. Watch a deploy under the repository's **Actions** tab; a red `deploy` job says which step failed. If Render was busy with another deploy, the job says so: re-run it with **Re-run failed jobs**.

It needs three GitHub Actions secrets, set once with `gh` (each command asks for the value and doesn't show it):

```bash
gh secret set RENDER_API_DEPLOY_HOOK --repo StringMeUp/recipe-box   # Render → API → Settings → Deploy Hook
gh secret set RENDER_SITE_DEPLOY_HOOK --repo StringMeUp/recipe-box  # Render → static site → Settings → Deploy Hook
gh secret set CI_RENDER_API_KEY --repo StringMeUp/recipe-box        # see below
gh secret list --repo StringMeUp/recipe-box                         # names only
```

`CI_RENDER_API_KEY` is a Render API key (Account Settings → API Keys) scoped to this workspace with only **Deploys → Deployment information: Read**: it can see deploy status and nothing else. Starting a deploy needs no key, because each hook URL is its own secret. GitHub doesn't allow secret names that start with `GITHUB_`.

**Manual Deploy** in the Render dashboard still works as a fallback, for example when GitHub Actions is down.

**Once:**

1. Install Terraform: `brew install hashicorp/tap/terraform`
2. In Render: avatar → Account Settings → API Keys → Create API Key. Keep it in a password manager.
3. In a terminal (these last only for that window; never put them in a file):
   ```bash
   export RENDER_API_KEY=<your key>
   curl -s -H "Authorization: Bearer $RENDER_API_KEY" https://api.render.com/v1/owners   # shows your workspace id
   export RENDER_OWNER_ID=<the workspace id, starting with tea->
   ```
   Use the workspace id (`tea-…`), not your user id (`usr-…`): Render answers `not found: owner` for a user id. If there is no `tea-` id, create a workspace in the dashboard, then a new API key inside it.

4. Allow your own IP to reach the database (everyone else is refused; the API isn't affected, it uses Render's private network):
   ```bash
   cp infra/terraform.tfvars.example infra/terraform.tfvars
   curl -s https://api.ipify.org      # your IP; put it in infra/terraform.tfvars as "<ip>/32"
   ```
   In the same file, give each of `jwt_secret`, `ingest_api_key`, `embed_webhook_secret` and `ask_webhook_secret` its own new value from `openssl rand -hex 32`, and save all four in your password manager. Make a fifth the same way for `IMPORT_WEBHOOK_SECRET`: it goes only into n8n Cloud (step 9.3) and your password manager, not into Terraform.
   When your IP changes (DataGrip or psql stop connecting), update that file and run `terraform -chdir=infra apply`. git ignores `terraform.tfvars`.

**First deployment, in two stages,** from the repository root:

```bash
terraform -chdir=infra init

# Stage 1: the database alone
terraform -chdir=infra apply -target=render_postgres.db

# Role check: vector and CREATE ROLE must work for step 9.3. Uses psql from the local Postgres
# container (docker compose up -d first); the URL is read inside the command, so it's never shown.
docker compose exec -T postgres psql "$(terraform -chdir=infra output -raw database_external_url)" \
  -v ON_ERROR_STOP=1 -c "CREATE EXTENSION IF NOT EXISTS vector;" \
  -c "CREATE ROLE n8n_rag_check;" -c "DROP ROLE n8n_rag_check;"
# Expect CREATE EXTENSION, CREATE ROLE, DROP ROLE. Anything else: stop here.

# Stage 2: the API, the site and the CORS env group
terraform -chdir=infra apply
terraform -chdir=infra output
```

**Once after the first full apply:** in the Render dashboard, `recipe-box-api` → Manual Deploy → Deploy latest commit. The API's first deploy starts before the `recipe-box-cors` env group is linked, so it runs without `CORS_ORIGINS` and the live site's requests are blocked until this redeploy. The same goes for any later change to that env group.

Terraform creates the services outside any Render project. You can move them into one in the dashboard; Terraform ignores which project they're in (`ignore_changes = [environment_id]`).

The API's first build takes a few minutes: it installs the Python packages and downloads the embedding model. Its start command runs `alembic upgrade head` before the server starts. To read a secret later: `terraform -chdir=infra output -raw ingest_api_key` (or your password manager). Never commit `infra/terraform.tfstate`; losing it means Terraform no longer knows the services, so keep a private backup.

### Rotating secrets

On 26 Dec every secret was rotated out of precaution: during step 10.5 a secret scan run by Claude Code read the git-ignored `.env` and Terraform state by mistake. Nothing was committed or sent anywhere (see `specs/2026-12-26-terraform-after-rotation/`). The order that worked, without losing data:

1. Make new values with `openssl rand -hex 32` and save them in your password manager.
2. Render → `recipe-box-api` → *Environment*: replace `JWT_SECRET`, `INGEST_API_KEY`, `EMBED_WEBHOOK_SECRET` and `ASK_WEBHOOK_SECRET`, then deploy (*Save, rebuild, and deploy*, or *Manual Deploy*). A new `JWT_SECRET` logs everyone out.
3. n8n Cloud → *Credentials*: the new values in `Recipe Box ingest key`, `Import webhook secret`, `Embed webhook secret` and `Ask webhook secret`.
4. Database: Render → `recipe-box-db` → *Credential Rotation* → new default credentials. Put the new **Internal** Database URL into the API's `DATABASE_URL` (keep the start of the old value) and deploy, the new **External** user and password into DataGrip, check the site, then delete the old credential. `n8n_rag` isn't affected.
5. `infra/terraform.tfvars`: the four new values. Then `terraform -chdir=infra plan` must show no change to any resource. `ignore_changes = [database_user]` keeps the new database user from looking like a reason to replace the database. Only then `terraform -chdir=infra apply`, which only saves the new outputs.

### n8n Cloud (step 9.3)

The three workflows run on n8n Cloud. Terraform gives the API `N8N_URL` and adds n8n Cloud's published addresses to the database's allow list, next to yours. Those addresses are shared by every n8n Cloud customer, so `n8n_rag`'s password and SSL are what stop a stranger; the role is limited to 5 connections and 10-second queries (an accepted risk, see `specs/tech-stack.md` "Access"). Once, from the repository root, with `docker compose up -d` running for its `psql`:

1. **Terraform and `N8N_URL`:** the Render provider (1.9.2) can't update a free web service: every update fails with "maintenance mode can only be configured for non-free tier services" ([provider issue #80](https://github.com/render-oss/terraform-provider-render/issues/80)). So:
   - In the Render dashboard, project `recipe-box` → `recipe-box-api` → *Environment*, add `N8N_URL` = `https://recipeboxsam.app.n8n.cloud` (the same value as in `infra/main.tf`) → *Save, rebuild, and deploy*.
   - `terraform -chdir=infra apply -target=render_postgres.db` adds n8n Cloud's addresses to the database's allow list.
   - `terraform -chdir=infra plan` then shows no real change to the API.
2. **The role on Render:** run the script, then set a random password of at least 32 characters from your password manager (psql asks for it):
   ```bash
   docker compose exec -T postgres psql "$(terraform -chdir=infra output -raw database_external_url)" -v ON_ERROR_STOP=1 < n8n/rag-role.sql
   docker compose exec postgres psql "$(terraform -chdir=infra output -raw database_external_url)" -c '\password n8n_rag'
   docker compose exec postgres psql "$(terraform -chdir=infra output -raw database_external_url)" -c "SELECT rolconnlimit, rolconfig FROM pg_roles WHERE rolname = 'n8n_rag'"
   # 5 | {statement_timeout=10s}
   ```
3. **Credentials** in n8n Cloud (*Overview* → *Create* → *Credential*), typed in by hand; none goes into a file:
   - `Recipe Box DB (n8n_rag)` (Postgres): the **external** host name and the database name from the Render dashboard (`recipe-box-db` → Connections; n8n Cloud is outside Render; Render adds a suffix to the name, such as `recipes_ez24`), user `n8n_rag`, the password from step 2, SSL **require**
   - `Anthropic`: a new Claude API key just for n8n Cloud, so the local one can be revoked on its own
   - the four Header Auth credentials from "n8n's credentials" above, with the **live** values: `terraform -chdir=infra output -raw ingest_api_key`, `… embed_webhook_secret` and `… ask_webhook_secret`, and the import secret from your password manager
4. **Workflows:** first delete any older copies in n8n Cloud, so you can't publish the wrong one. Then *Import from File…* each of `n8n/import-recipes.json`, `n8n/embed-recipes.json` and `n8n/ask-agent.json` (they already call the live API), check every node's credential, *Save* and *Publish*. n8n may attach the wrong Header Auth credential on import, so check these by name:

   | Workflow | *Webhook* node | Backend node |
   |---|---|---|
   | Import recipes | `Import webhook secret` | *Send to backend*: `Recipe Box ingest key` |
   | Embed recipes | `Embed webhook secret` | *Get vectors*: `Recipe Box ingest key` |
   | Ask agent | `Ask webhook secret` | *Embed question*: `Recipe Box ingest key` |

   The Postgres nodes and `search_recipes` use `Recipe Box DB (n8n_rag)`, and *Anthropic Chat Model* uses `Anthropic`. Each webhook then answers `403` to a wrong secret and runs with the right one:
   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" -X POST https://recipeboxsam.app.n8n.cloud/webhook/embed-recipes \
     -H "X-Webhook-Secret: $(terraform -chdir=infra output -raw embed_webhook_secret)"   # 202
   ```
5. **Try it:** run "Import recipes" by hand (new recipes appear on the live site; a second run adds no duplicates), then "Embed recipes" by hand, then ask a question on the live site's Ask page. Its recipes are headed "Sources".
6. **Claude Code:** `n8n-mcp` in `.mcp.json` points at n8n Cloud's MCP server (`https://recipeboxsam.app.n8n.cloud/mcp-server/http`). Turn on MCP access in n8n Cloud's settings, then type `/mcp` in Claude Code and log in. To work on the local n8n instead, point it back at `http://localhost:5678/mcp-server/http` without committing that.


## How this project is built

This project uses **spec-driven development**. The constitution in `specs/` is the source of truth:

- [specs/mission.md](specs/mission.md): what the app does, for whom, and what's out of scope
- [specs/tech-stack.md](specs/tech-stack.md): tools, data model, API, access rules, n8n and deployment
- [specs/roadmap.md](specs/roadmap.md): the course's 10 phases, split into 34 steps

Every step follows the same loop:

1. A branch `feature/phase-<N>-<M>-<name>` from `main`.
2. A spec folder `specs/YYYY-MM-DD-<name>/` with `requirements.md`, `plan.md` and `validation.md`, reviewed before any code.
3. One commit: the spec, the code, its tests and docs together (a second only if extremely necessary).
4. Every check in `validation.md` passes, then a pull request that merges into `main`.

The code is written with Claude Code, following the rules in [CLAUDE.md](CLAUDE.md), and reviewed by the author.

## Roadmap

| Phase | Steps | Dates |
|---|---|---|
| 1. Constitution and skeleton | 1.1–1.7 | 23–25 Dec |
| 2. Database schema | 2.1–2.2 | 25–26 Dec |
| 3. Authentication | 3.1–3.2 | 26–27 Dec |
| 4. Core backend | 4.1–4.2 | 27–28 Dec |
| 5. Automation (n8n) | 5.1 | 28 Dec |
| 6. Core frontend | 6.1–6.3 | 29 Dec |
| 7. MCP server | 7.1 | 30 Dec |
| 8. RAG ("Ask") | 8.1–8.4 | 31 Dec |
| 9. Deployment and CI/CD | 9.1–9.6 | from 25 Dec, in order |
| 10. Final polish | 10.1–10.6 | from 25 Dec, in order |

All phases are done (✅ in [specs/roadmap.md](specs/roadmap.md)), ahead of the course deadline, Sun 10 January.
