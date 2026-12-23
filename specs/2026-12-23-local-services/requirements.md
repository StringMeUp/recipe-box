# Step 1.2: Local services: requirements

- **Branch:** `feature/phase-1-2-local-services`

## Context
Every later step needs a local Postgres, and step 6.1 needs n8n. The constitution fixes the values: Postgres 17 on `localhost:5432` with user `app`, password `app` and database `recipes`, n8n 2.49.9 on `localhost:5678`, and backend tests in a separate database `recipes_test` on the same server.

## In scope
- `docker-compose.yml` with the services `postgres` and `n8n`, each with a health check, so `docker compose up -d --wait` returns only when both are ready
- `docker/postgres/init/01-create-test-db.sql`, which creates `recipes_test`
- The README quick start: start, check, stop and reset the services

## Out of scope
- The backend and frontend (steps 1.3 and 1.4); they run outside Docker
- n8n's environment variables, env access and the workflow (step 6.1)
- n8n on Render with Postgres storage (step 9.2)

## Decisions
- **Project name `recipe-box`**, so volumes and containers don't mix with the old `ai-news` project.
- **Ports bound to `127.0.0.1`** only, so nothing on the local network can reach the database or n8n.
- **Named volumes** `postgres_data` and `n8n_data`, so data survives `docker compose down`. `down -v` resets everything.
- **n8n keeps its own data in its volume** (SQLite, the default). The Postgres schema `n8n` is only for Render, where there's no disk.
- **`recipes_test` comes from an init script.** Postgres runs `/docker-entrypoint-initdb.d` only on the first start of an empty volume. An existing volume needs `down -v` once.
- **Health checks:** `pg_isready` for Postgres, `GET /healthz` for n8n. Both images include the tools.
- **Time zone `Europe/Sarajevo`** for n8n, so the daily schedule in step 6.1 runs at local time.
- **No `.env` needed yet.** Compose uses only fixed local values in this step.
- **Machine setup, not in the repo:** on this Mac, Homebrew's Compose is registered as a Docker plugin (`cliPluginsExtraDirs` in `~/.docker/config.json`) so `docker compose` works. The README mentions it for Homebrew installs.
- **No automated tests in this step:** there's no app code. The checks in `validation.md` run the real services.
