---
name: run-app
description: Start Recipe Box locally (Postgres and n8n in Docker, the FastAPI backend and the Vite frontend) so it can be tried in the browser. Use when asked to run, start or launch the app, or before a browser check.
allowed-tools: Bash("${CLAUDE_SKILL_DIR}/scripts/run.sh")
---

# Run Recipe Box locally

`scripts/run.sh` starts everything from the project root:

1. `docker compose up -d --wait`: Postgres on `localhost:5432` and n8n on `localhost:5678`
2. in `backend/` with `.venv`: `alembic upgrade head`, then `uvicorn app.main:app --reload` on port 8000
3. in `frontend/`: `npm run dev` on port 5173

It needs the one-time setup from the README: `.env`, `backend/.venv` and `npm install` in `frontend/`.

## Steps

1. If `curl -s localhost:8000/api/health` and `curl -s -o /dev/null localhost:5173` already answer, the app is running: say so and stop.
2. Run `"${CLAUDE_SKILL_DIR}/scripts/run.sh"` with `run_in_background: true`. It runs until stopped.
3. Wait until `GET http://localhost:8000/api/health` returns `{"status":"ok"}` and `http://localhost:5173` returns `200`, checking once a second for up to 60 seconds. If either doesn't answer, read the task's output and report the error as it is.
4. Tell the user the addresses: frontend http://localhost:5173, API docs http://localhost:8000/docs, n8n http://localhost:5678.
5. To stop, stop that background task by its id. That stops the backend and the frontend. Docker keeps running; `docker compose stop` stops it, which the user decides.

The user can also run the script in their own terminal: `.claude/skills/run-app/scripts/run.sh`, and Ctrl+C to stop.
