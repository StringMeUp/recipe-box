# Step 2.2: Recipes, recipe tags and favorites: validation

Run with `docker compose up -d --wait` running and `.venv` active in `backend/`.

```bash
git diff --name-only main...HEAD
alembic upgrade head && alembic downgrade base && alembic upgrade head && alembic check
pytest -v
```

- [x] The diff lists only `specs/`, `backend/app/models/`, `backend/alembic/versions/` and `backend/tests/` (and `README.md` if it needed a fix). Also `CLAUDE.md`: the user asked for the change to commits per step on this branch
- [x] Upgrade, downgrade, upgrade again and `alembic check` all succeed on `recipes`
- [x] In `psql`, `\d recipes` shows the checks, the generated `search_vector`, the GIN index and the two indexes; `\d recipe_tags` and `\d favorites` show the cascades
- [x] `pytest` passes, the 2.1 tests and the new tests included
- [x] Each new test fails when its constraint, cascade or weight is removed on purpose (then put back)
- [x] A test run leaves no rows behind in `recipes_test` and doesn't touch `recipes`
- [x] The roadmap shows phase 1 ✅, and the 2.1 validation has its CI box ticked
- [ ] The CI backend job passes on the pushed pull request (user confirms)
