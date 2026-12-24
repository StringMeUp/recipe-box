#!/usr/bin/env bash
# Starts Recipe Box locally: Postgres and n8n in Docker, then the backend and the frontend.
# Ctrl+C stops the backend and the frontend. Docker keeps running; stop it with `docker compose stop`.
set -euo pipefail
# The script lives in .claude/skills/run-app/scripts/, so go to the project root first.
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"

docker compose up -d --wait

(
  cd backend
  source .venv/bin/activate
  alembic upgrade head
  exec uvicorn app.main:app --reload
) &
BACKEND=$!

(cd frontend && exec npm run dev) &
FRONTEND=$!

trap 'kill $BACKEND $FRONTEND 2>/dev/null' INT TERM EXIT

echo "Frontend: http://localhost:5173   API: http://localhost:8000/docs   n8n: http://localhost:5678"
wait
