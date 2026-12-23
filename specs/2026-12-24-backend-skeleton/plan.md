# Plan — Step 1.3: Backend skeleton and health check

1. **Scaffold the backend**
   - `backend/requirements.txt`: `fastapi`, `uvicorn[standard]`, `sqlalchemy`, `pydantic`, `pydantic-settings`, `psycopg[binary]`, `alembic`, `pytest`, `httpx` (needed by `TestClient`) — all pinned with `==`.
   - `backend/app/__init__.py`, empty `app/{models,schemas,routers,services}/__init__.py`.
   - Commit: "Scaffold backend package structure"

2. **Settings and database**
   - `app/config.py`: `Settings(BaseSettings)` with `database_url`, `cors_origins` (`List[str]`, comma-split), model config pointing at `../.env`, extra vars ignored, a validator rewriting the `DATABASE_URL` scheme.
   - `app/database.py`: `engine = create_engine(settings.database_url)`, `SessionLocal`, `Base = declarative_base()` (empty for now), a `get_db` dependency.
   - Commit: "Add settings and database session"

3. **App and health endpoint**
   - `app/routers/health.py`: `GET /api/health` using `get_db`, runs `SELECT 1`, returns `200`/`503`.
   - `app/main.py`: creates the `FastAPI` app, adds `CORSMiddleware` with `settings.cors_origins`, includes the health router under `/api`.
   - Commit: "Add FastAPI app with CORS and health endpoint"

4. **Alembic**
   - `alembic init alembic`, then point `env.py` at `settings.database_url` and `Base.metadata` (empty), drop the hardcoded URL from `alembic.ini`.
   - Verify `alembic upgrade head` runs cleanly with no migrations yet.
   - Commit: "Configure Alembic against app settings"

5. **Tests**
   - `backend/tests/conftest.py`: a `TestClient` fixture; a fixture that overrides `get_db` to raise, for the down case.
   - `backend/tests/test_health.py`: the two cases from requirements.md.
   - Run `pytest` locally against `recipes_test` (Postgres from `docker compose up -d --wait`), confirm both pass.
   - Commit: "Add health endpoint tests"

6. **README**
   - Add the "Backend" quick-start section (venv, install, `alembic upgrade head`, `uvicorn app.main:app --reload`, port 8000), matching the CLAUDE.md "Local environment" section already there.
   - Commit: "Document backend quick start in README"
