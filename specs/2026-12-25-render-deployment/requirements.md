# Step 9.2: First deployment on Render: requirements

## Context
Everything runs only on the Mac so far. This step puts Postgres, the API and the React site on Render's free plan, created by Terraform (`infra/`), so the app has a live URL. n8n stays local until 9.3, so the live API starts with `N8N_URL` empty: no embed call after saving, and "Ask" shows keyword results without an answer (Principle 3). Deploys from CI come in 9.4.

## Scope in
- **Role and extension check first.** Render's docs confirm `vector` (`CREATE EXTENSION vector`, Postgres 13+) but say nothing about `CREATE ROLE` on the free plan. So the user first runs `terraform apply -target=render_postgres.db` (the database alone), then a check over the external URL: `CREATE EXTENSION IF NOT EXISTS vector`, `CREATE ROLE n8n_rag_check`, `DROP ROLE n8n_rag_check`. If either fails, stop and report: 9.3 needs both.
- **`infra/main.tf`** (with `versions.tf`, `variables.tf`, `outputs.tf` if that reads better), provider `render-oss/render` ~> 1.9 and `hashicorp/random` ~> 3.7, lock file committed:
  - `render_postgres` `recipe-box-db`: free plan, Frankfurt, Postgres 17, database `recipes`, user `app`, reachable from outside Render only from the addresses in `db_allowed_cidrs` (the user's IP, in the git-ignored `terraform.tfvars`; n8n Cloud's published addresses added in 9.3).
  - `render_web_service` `recipe-box-api`: free plan, Frankfurt, native Python runtime, root `backend`, repo `https://github.com/StringMeUp/recipe-box`, branch `main`, auto-deploy off. Build: `pip install -r requirements.txt && python -m scripts.download_model`. Start: `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Health check `/api/health`. Env: `PYTHON_VERSION=3.13.18`, `DATABASE_URL` (the internal URL), `JWT_SECRET`, `INGEST_API_KEY`, `EMBED_WEBHOOK_SECRET`, `ASK_WEBHOOK_SECRET`. `N8N_URL` is left out, so the backend's default, empty, applies until 9.3.
  - `render_static_site` `recipe-box`: root `frontend`, build `npm ci && npm run build`, publish `dist`, auto-deploy off, `NODE_VERSION=24`, `VITE_API_URL` = the API's URL, and a rewrite `/*` → `/index.html` so a reload on `/recipes/5` works.
  - `render_env_group` `recipe-box-cors` with `CORS_ORIGINS` = the site's URL, linked to the API. This breaks the loop: the site needs the API's address and the API needs the site's.
  - `random_password` for `JWT_SECRET`, `INGEST_API_KEY` and the three webhook secrets (`IMPORT_WEBHOOK_SECRET` is only an output for 9.3). Outputs: the two URLs (plain) and the secrets and database URL (sensitive, read with `terraform output -raw <name>`).
- **README:** a "Deploy to Render" section: install Terraform, the Render API key, the two-stage apply, the role check, the live URLs. "Live app" filled in with the URLs.
- **Live check:** the live page lists tags, a user registers, logs in and writes a recipe; `/api/health` answers `200`; reloading a recipe page works. The live database starts empty: the daily import comes with n8n in 9.3.

## Scope out
- n8n on n8n Cloud, the `n8n_rag` role on Render, `N8N_URL` (9.3); deploy hooks and CI deploys (9.4); remote MCP (9.5)
- Copying local recipes to Render. The live list is empty until 9.3's import, apart from recipes written by hand.
- Remote Terraform state: local state, as in `tech-stack.md`.

## Decisions
- **The user chose:** Frankfurt; Terraform from Homebrew (`brew install hashicorp/tap/terraform`); the database first open to any IP, then, after seeing it live, only from listed addresses (the user's IP now, n8n Cloud's in 9.3), with the password and TLS as before; the names `recipe-box-db`, `recipe-box-api` and `recipe-box-sam` (the site was first `recipe-box`, which Render gave as `recipe-box-5r4l` because the name is taken; the user picked `recipe-box-sam` for a clean address).
- **Free plan in Terraform:** the provider's docs don't list `free` for a web service, but `terraform validate` with provider v1.9.2 accepts it for the web service and the database (checked in Docker before this spec).
- **Two-stage apply** so the role check runs before anything depends on the database.
- **Auto-deploy off** from the start (`auto_deploy_trigger = "off"`), as in `tech-stack.md`. Until 9.4, a merge is deployed with the "Manual Deploy" button in Render.
- **The model download in the build:** files written into the project folder during the build are kept for the start; Render's "ephemeral filesystem" only loses changes made while running. The live `/api/health` and an embeddings call in 9.3 confirm it. Nothing calls `/api/embeddings` in 9.2.
- **Render projects stay in the dashboard:** the services can be moved into a project there; Terraform ignores `environment_id` (added during the step, after the first move showed up as a change).
- **`PYTHON_VERSION` pinned** to 3.13.18 (the Mac's version), since Render now defaults to 3.14.

## Secrets you set

| Secret | Where it goes | How to make or find it |
|---|---|---|
| `RENDER_API_KEY` | Your shell, `export` before `terraform` (never in a file) | Render → Account settings → API keys → Create |
| `RENDER_OWNER_ID` | Your shell, like the key (an id, not secret, but kept beside it) | `GET https://api.render.com/v1/owners` with the key: the workspace id starting with `tea-` (a `usr-` id gives `not found: owner`) |

Terraform generates the app's five secrets; they live only in local state and on Render. Claude never runs `terraform output` or reads the state.
