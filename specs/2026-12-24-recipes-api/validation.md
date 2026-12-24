# Step 4.1: Recipes CRUD API: validation

Run with `docker compose up -d --wait` running and `.venv` active in `backend/`.

```bash
git diff --name-only main...HEAD
pytest -v
uvicorn app.main:app --reload
```

- [x] The diff lists only `specs/`, `README.md`, `backend/app/` and `backend/tests/`
- [x] `pytest` passes, the new recipe tests included (105 tests)
- [x] Each of these makes a test fail when broken on purpose (then put back): the owner check, the check for an imported recipe, the unknown tag check, trimming the title
- [x] With the server running: the README's `curl` example creates a recipe and reads it back, and `PUT` and `DELETE` by another user give `403`
- [x] `/docs` lists the five recipe endpoints
- [x] A test run leaves no rows behind in `recipes_test` and doesn't touch `recipes`

The live check used two throwaway users, deleted afterward: a recipe created by one could be read by a visitor, `PUT` and `DELETE` by the other gave `403`, and the owner's `PUT` (`200`) and `DELETE` (`204`) worked, after which `GET` gave `404`. Each broken rule made 2 to 4 recipe tests fail.
