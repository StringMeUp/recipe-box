# Step 4.1: Recipes CRUD API: validation

Run with `docker compose up -d --wait` running and `.venv` active in `backend/`.

```bash
git diff --name-only main...HEAD
pytest -v
uvicorn app.main:app --reload
```

- [ ] The diff lists only `specs/`, `README.md`, `backend/app/` and `backend/tests/`
- [ ] `pytest` passes, the new recipe tests included
- [ ] Each of these makes a test fail when broken on purpose (then put back): the owner check, the check for an imported recipe, the unknown tag check, trimming the title
- [ ] With the server running: the README's `curl` example creates a recipe and reads it back, and `PUT` and `DELETE` by another user give `403`
- [ ] `/docs` lists the five recipe endpoints
- [ ] A test run leaves no rows behind in `recipes_test` and doesn't touch `recipes`
