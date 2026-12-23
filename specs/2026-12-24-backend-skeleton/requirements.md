# Requirements — Step 1.3: Backend skeleton and health check

## Context
First backend code. No tables yet (that's phase 2) — this step only needs the FastAPI app to start, read config, allow the frontend's origin, and prove it can reach Postgres.

## Scope in
- `backend/` with the structure from `specs/tech-stack.md`: `app/{main,config,database}.py`, empty `app/{models,schemas,routers,services}/` packages (with `__init__.py`), `alembic/`, `tests/`, `requirements.txt`.
- `app/config.py`: `pydantic-settings` `Settings`, reads `../.env` if present, real env vars win, unknown vars ignored. Rewrites `DATABASE_URL` so `postgres://` or `postgresql://` becomes `postgresql+psycopg://`. `CORS_ORIGINS` is comma-separated and parsed into a list of origins.
- `app/database.py`: SQLAlchemy 2 engine and session, built from `settings.DATABASE_URL`.
- `app/main.py`: FastAPI app, CORS middleware using the parsed origin list, includes the health router.
- `GET /api/health`: runs `SELECT 1` through the DB session; `200 {"status":"ok"}` when it succeeds, `503 {"detail": "..."}` when the DB raises.
- Alembic initialized against `app.database`'s metadata (empty for now — no models yet), configured to read `DATABASE_URL` from settings rather than a hardcoded `alembic.ini` URL. `alembic upgrade head` succeeds with zero migrations.
- Tests (`pytest` + `TestClient`):
  - `GET /api/health` → `200` against the real local Postgres (`recipes_test`, per tech-stack.md — tests never touch `recipes`).
  - `GET /api/health` → `503` with the DB dependency overridden to raise, per the user's choice.
- `requirements.txt` pinned with `==` (pip freeze style).

## Scope out
- Any table, model, or migration with content (phase 2).
- Auth, recipes, tags, or any other endpoint (later phases).
- Frontend changes (step 1.4).
- CI workflow (step 1.5) — tests just need to pass locally for this step.

## Decisions
- `CORS_ORIGINS` is split on commas into a list (supports multiple origins; today there's only one).
- The DB-down health test overrides the DB dependency with one that raises, instead of pointing at a real unreachable host — faster and more reliable.
- `requirements.txt` uses exact (`==`) pins.
- Health check query is a plain `SELECT 1`.
