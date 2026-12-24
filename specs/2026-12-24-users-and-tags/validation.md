# Step 2.1: Users and tags: validation

Run with `docker compose up -d --wait` running and `.venv` active in `backend/`.

```bash
git diff --name-only main...HEAD
alembic upgrade head && alembic downgrade base && alembic upgrade head
pytest -v
```

- [x] The diff lists only `specs/`, `README.md`, `backend/app/models/`, `backend/alembic/` and `backend/tests/`
- [x] Upgrade, downgrade and upgrade again all succeed on `recipes`
- [x] In `psql`, `\d users` shows the unique email and the lower-case check, and `SELECT name FROM tags` lists the five tags
- [x] `alembic check` reports no differences between models and migrations
- [x] `pytest` passes, the new schema tests included
- [x] Each schema test fails when its constraint or seed row is removed on purpose (then put back)
- [x] A test run leaves no rows behind in `recipes_test.users`, and doesn't touch `recipes`
- [x] The CI backend job passes on the pushed pull request (user confirms)
