# Roadmap

Ten phases, as set by the course's "Requirements and Grading", split into 34 small steps. Each step has its own spec folder, branch and pull request, and never covers two phases. Finish a step, with its tests, before the next one.

A step gets ✅ when it's done and reviewed. A phase gets ✅ when all its steps are done. Phases 1–8, 10.1 and 10.2 kept their planned days. The steps left after the re-plan on 25 Dec (9.1–9.6 and 10.3–10.6) have no fixed day: they're done in order, in about three days. The course deadline, Sun 10 January, is the hard limit.

Automation comes before the core frontend, the other way round from the course's list. Until the import exists the database has no recipes, so the list page would have nothing to show and its search, tag filter and "Load more" couldn't be tried by hand. The course's Phase 5 is Phase 6 here, and its Phase 6 is Phase 5.

Two steps a day only works if each spec and pull request is reviewed the same day.

## Phase 1: Constitution and skeleton (Wed 23 – Fri 25 Dec) ✅
Done when the constitution and agent rules are committed, the backend, the React app and PostgreSQL run locally, and a health endpoint answers.

### 1.1 Constitution (Wed 23 Dec) ✅
- `specs/`, `CLAUDE.md`, a detailed `README.md` and `.env.example`

### 1.2 Local services (Wed 23 Dec) ✅
- Postgres and n8n in Docker Compose, and the README quick start

### 1.3 Backend skeleton and health check (Thu 24 Dec) ✅
- FastAPI app with the agreed structure, settings, CORS and Alembic (no tables yet)
- `GET /api/health`, with tests for a working and an unreachable database

### 1.4 Frontend skeleton (Thu 24 Dec) ✅
- Vite, React, Tailwind, React Router and `services/api.js`; the page shows whether the API answers
- Vitest tests for both cases

### 1.5 PR draft command (Wed 23 Dec) ✅
- `.claude/commands/pr-draft.md`: drafts a PR title and description from the branch's commits and its spec folder, without opening the PR

### 1.6 Review fixes (Wed 23 Dec) ✅
- Fixes from a review of 1.1–1.5: README step numbers, spec folder dates, validation checklists, a test for the settings, and CLAUDE.md's attribution rule

### 1.7 Tests in CI (Fri 25 Dec) ✅
- `.github/workflows/ci.yml` for pull requests and `main`: backend tests against Postgres 17, frontend tests and build

## Phase 2: Database schema (Fri 25 – Sat 26 Dec) ✅
Done when all tables are created by migrations, with seed data and tests.

### 2.1 Users and tags (Fri 25 Dec) ✅
- The two tables, with the five tags as seed data
- Tests for a unique email, the lower-case check and the seeded tags

### 2.2 Recipes, recipe tags and favorites (Sat 26 Dec) ✅
- The three tables, with cascade deletes and the full-text search column
- Tests for a unique `external_id`, both many-to-many links and the cascades

## Phase 3: Authentication (Sat 26 – Sun 27 Dec) ✅
Done when users can register, log in and log out, routes are protected, and there are tests.

### 3.1 Login API (Sat 26 Dec) ✅
- Register, log in and `me`; hashed passwords; a login check for protected endpoints
- Tests for a duplicate email, a wrong password, and a missing or expired token

### 3.2 Login pages (Sun 27 Dec) ✅
- Register and login pages, log out, and the token in `services/api.js`
- Protected pages send a visitor to the login page; Vitest tests

## Phase 4: Core backend (Sun 27 – Mon 28 Dec) ✅
Done when the API endpoints for the main entities are validated and tested.

### 4.1 Recipes CRUD API (Sun 27 Dec) ✅
- Create, read, update and delete recipes, with validation; only the owner changes a recipe
- Tests for `401`, `403`, `404`, `422` and each successful action

### 4.2 List, filters and favorites API (Mon 28 Dec) ✅
- Tags, text search, "mine", "favorites" and paging; favorites for each user; `GET /api/tags`
- Tests for each filter, paging and two users' favorites

## Phase 5: Automation (Mon 28 Dec) ✅
Done when the workflow runs against the app and its export is in the repository.

### 5.1 Daily recipe import (Mon 28 Dec) ✅
- `POST /api/recipes/import` with the ingest key, and `n8n/import-recipes.json`
- Tests for a new recipe, a duplicate, the tag mapping and a wrong key; README steps; a second run adds no duplicates

## Phase 6: Core frontend (Tue 29 Dec) ✅
Done when there are React pages for the main entities, using the API.

### 6.1 Recipe list and recipe page (Tue 29 Dec) ✅
- Card grid, tag filter, search, "Load more", the recipe page, and loading, empty and error states

### 6.2 Playwright MCP UI check (Tue 29 Dec) ✅
- Playwright MCP in `.mcp.json` and a `/ui-check` skill that opens the running app, clicks through it, reads console errors and takes desktop and phone screenshots
- `CLAUDE.md` runs it before every hand-over that touches the app

### 6.3 Recipe forms and favorites (Tue 29 Dec) ✅
- Create and edit forms with clear errors, delete with confirmation, the heart button, "My recipes" and "My favorites"

## Phase 7: MCP server (Wed 30 Dec) ✅
Done when at least 3 tools work from an agent.

### 7.1 MCP server (Wed 30 Dec) ✅
- `backend/app/mcp_server.py` (stdio) with `search_recipes`, `get_recipe` and `add_recipe`
- Tests through an in-memory MCP client, README steps for Claude Code, and a check that it works from Claude Code

## Phase 8: RAG (Thu 31 Dec) ✅
Done when "Ask" answers with sources, through hybrid search (pgvector and full-text search) run by two n8n workflows: one embeds new recipes, and an AI agent searches them and answers. Re-planned on 25 Dec: see Principle 1 in `mission.md`.

### 8.1 Embedding endpoint and pgvector (Thu 31 Dec) ✅
- **First, before any migration:** a memory check. The backend with the model loaded runs in a Linux container limited to 512 MB, embeds 50 recipes in small batches and answers 10 questions. If it's killed or peaks above 400 MB, stop and report to the user.
- Postgres switched to the `pgvector/pgvector` image for Postgres 17, locally and in CI; the local data is kept
- A migration enables `vector` and adds the nullable `recipes.embedding vector(768)` with an HNSW cosine index
- `POST /api/embeddings` with the ingest key, Nomic's prefixes added by the backend, and the model downloaded at build time
- Tests with a fake model, for both prefixes, the order of the vectors, the limits and a wrong key

### 8.2 n8n workflow "Embed recipes" (Thu 31 Dec) ✅
- `n8n/embed-recipes.json`: webhook with a secret, hourly schedule, and by hand. It embeds recipes without an embedding in batches and writes only `embedding`
- `n8n/rag-role.sql` for the `n8n_rag` role
- After a create, update or import, the backend clears the embedding and calls the webhook in the background
- Tests with a fake n8n client: the embedding is cleared, the webhook is called, and a failing n8n still saves the recipe. By hand: a run embeds every recipe

### 8.3 n8n workflow "Ask agent" (Thu 31 Dec) ✅
- `n8n/ask-agent.json`: webhook with a secret, the question embedded, an AI Agent node with Claude and one tool that runs the hybrid query (vector plus keywords, Reciprocal Rank Fusion, top 5)
- It returns the answer and the recipe ids from the search result
- About 10 test questions with expected recipes, and a comparison of keyword-only, vector-only and hybrid search

### 8.4 Ask API and page (Thu 31 Dec) ✅
- `POST /api/ask` calls the agent with a timeout and loads the sources by id; a keyword search in the backend when n8n fails or sleeps
- The Ask page: a question box, a loading state, the answer and links to its sources
- Tests with a fake n8n client, for an answer, no match, a failure and a timeout; Vitest tests for the page

## Phase 9: Deployment and CI/CD ✅
Done when Terraform creates the hosting on Render, the workflows run on n8n Cloud, the live API limits login, register and Ask, CI tests every pull request and deploys every merge, the MCP server works against the live app, and the live URL works. Re-planned on 25 Dec: Render hosts Postgres, the API and the static site; n8n runs on n8n Cloud instead of Render (see `tech-stack.md`).

### 9.1 Preparation and re-plan ✅
- gitleaks over the git history and the working tree; rotation steps for anything found
- `tech-stack.md` and this roadmap rewritten for Render plus n8n Cloud, the remote MCP server and the Obsidian MCP

### 9.2 First deployment on Render ✅
- **First:** Render's Postgres offers `vector` and lets its user create a role
- `infra/main.tf` for Postgres, the API and the static site; the API's build downloads the embedding model; Terraform generates the app's secrets; the user runs `terraform apply`; the live page reaches the live API

### 9.3 Workflows on n8n Cloud ✅
- The three workflows changed so they don't read `$env`: the backend address written in, the ingest key and webhook secrets in Header Auth credentials; the local setup keeps working
- The `n8n_rag` role on the Render database; the user creates the credentials in n8n Cloud, imports the workflows and publishes them; the API's `N8N_URL` points there
- The daily import runs on n8n's schedule; "Ask" answers with sources on the live site; `n8n-mcp` in `.mcp.json` points at the cloud instance

### 9.4 Rate limits ✅
- Added on 26 Dec: login and register limited per IP, Ask per user, in memory with no new library; `429` with `Retry-After` and a message the pages show
- Backend tests for the limiter, the client IP and the three endpoints; frontend tests for the message

### 9.5 Deploy from CI ✅
- On a merge to `main`: tests, the Render deploy hooks, a wait until live, then a check of `/api/health`

### 9.6 Remote MCP server ✅
- The same three tools over streamable HTTP, served by the API (for example at `/mcp`), so an assistant can use the live app without cloning the repository
- Tests through an MCP client over HTTP; README steps for adding it to Claude Code; a check from Claude Code against the live API

## Phase 10: Final polish ✅
Done when the app has its new design, recipes show their videos, the Obsidian MCP works, the README tells the professor how to reach every part, all checks are green, and there are no known bugs.

Re-planned on 25 Dec: the UI got a redesign and a better search, and recipes got videos and source links. 10.1 and 10.2 ran before Phase 9, out of order, so the site goes live with the new design. Until the first `terraform apply` only the local database exists, so no live data needs a backfill: in 10.2 the local recipes are deleted after the migration and imported again. A second re-plan on 25 Dec added the Obsidian MCP, the docs and the final check (later 10.4–10.6). On 26 Dec, 10.3 was added for a bug the live UI check found, and done before 9.6, out of order like 10.1 and 10.2. Also on 26 Dec, the docs (10.5) and the final check (10.6) were merged into one step, 10.5, because little was left: both are Phase 10, and the course only forbids merging two phases. After 10.5, every secret was rotated out of precaution, and 10.6 brought Terraform in line with that.

### 10.1 Redesign and search fixes (Sat 26 Dec) ✅
- A new look for every page in the style of large recipe sites (big photos, a search box at the top, tag chips, clean cards), with our own colours and name: a header with a logo, the current page marked and a menu on phones; a recipe page with a photo on top, ingredients beside the steps on desktop
- The search updates as you type after a short pause, has a clear button, and an empty box shows every recipe again
- "← All recipes" goes back to the list with its filters; placeholder cards while loading; a recipe count; "Clear filters" when nothing matches; example questions on the Ask page
- Frontend only, no API change; Vitest tests for the search, the back link and the empty state

### 10.2 Recipe videos (Mon 28 Dec) ✅
- A migration adds `video_url` and `source_url`; the API, the form and the import workflow carry them, as in `tech-stack.md`
- The recipe page plays the YouTube video in the page, right under the title, and links to the original recipe; cards with a video have a badge
- Locally, after the migration: every recipe deleted (`DELETE FROM recipes`, which also removes their tags, favorites and embeddings; users stay), then the import webhook called in a loop (README steps) until there are at least 50 recipes with their links, so the list has five screens of 12 to scroll through, embedded by "Embed recipes" as usual
- Tests for a valid and an invalid video link, the import's mapping, and the recipe page with and without a video

### 10.3 Step numbers in imported recipes (Sat 26 Dec) ✅
- The import drops step lines that are only a number ("1", "STEP 2"), which TheMealDB sometimes writes on their own line; migration `0005` cleans the imported recipes saved before. User recipes don't change
- Tests for the import rule and for the migration

### 10.4 Obsidian MCP ✅
- An Obsidian MCP server added for Claude Code; the server, the vault and what Claude writes there are decided in the spec
- README steps and a check that Claude Code reads and writes a note

### 10.5 README, demo and final check ✅
- The README tells the professor how to reach the live frontend, the API and its docs, the database, n8n Cloud and the remote MCP server, how to run it locally and how to run the tests
- Phone and desktop check and a demo script (no recording: on 26 Dec the user dropped it, since the course doesn't ask for one)
- Every item in the course's "Requirements and Grading", phase by phase, checked against the live app and the repository; small gaps fixed, anything bigger reported to the user

### 10.6 Terraform after the key rotation ✅
- Why: in 10.5 a secret scan by Claude read the git-ignored `.env` and Terraform state by mistake; nothing was committed or sent anywhere, but the user rotated every secret and the database credential on 26 Dec
- `infra/` takes the four API secrets from the git-ignored `terraform.tfvars` instead of generating them; the database ignores `database_user`, so a credential rotation can't make Terraform replace it; `terraform plan` shows no change
- README "Rotating secrets" with the order that worked; `tech-stack.md` updated

## If time runs short

Every phase earns points, so none is cut. Deployment (9.2–9.5) comes first, since everything after it needs the live app. If n8n Cloud can't be used, the live `N8N_URL` stays empty: the live "Ask" shows keyword results without an answer, and the full "Ask" is shown locally. If the n8n trial ends before grading is over, the user pays for a month. If a step slips by more than a day, book a consultation with the professor early.
