# Validation — Step 1.3

Run with `docker compose up -d --wait` already running.

- [ ] In `backend/`, `python3.13 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` succeeds.
- [ ] `alembic upgrade head` succeeds with no migrations.
- [ ] `uvicorn app.main:app --reload` starts on port 8000 without errors.
- [ ] `curl http://localhost:8000/api/health` returns `200 {"status":"ok"}` while Postgres is running.
- [ ] Stopping Postgres (`docker compose stop postgres`) and calling `/api/health` again returns `503`; restart Postgres afterward (`docker compose start postgres`).
- [ ] `curl -H "Origin: http://localhost:5173" -i http://localhost:8000/api/health` shows an `Access-Control-Allow-Origin` header; a disallowed origin does not.
- [ ] `pytest` passes, including both health cases, against `recipes_test`.
- [ ] `recipes` database is untouched by the test run (tests only use `recipes_test`).
- [ ] README's backend section matches the actual commands.
