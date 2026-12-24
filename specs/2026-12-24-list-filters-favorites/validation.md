# Step 4.2: List, filters and favorites API: validation

Run with `docker compose up -d --wait` running and `.venv` active in `backend/`.

```bash
git diff --name-only main...HEAD
pytest -v
uvicorn app.main:app --reload
```

- [x] The diff lists only `specs/`, `README.md`, `backend/app/` and `backend/tests/`
- [x] `pytest` passes, the new filter, favorite and tag tests included (140 tests)
- [x] Each of these makes a test fail when broken on purpose (then put back): the `mine` owner condition, the `favorites` user condition, `total` counting only the page, `offset` ignored, the unknown tag check for `tag`
- [x] With the server running: the README's `curl` examples for a filter, a favorite and the tags give the answers shown
- [x] `/docs` lists `GET /api/tags`, `PUT /api/recipes/{id}/favorite` and the six list parameters
- [x] A test run leaves no rows behind in `recipes_test` and doesn't touch `recipes`

The live check used one throwaway user, deleted afterward: the filter example found its recipe, `mine=true` gave `401` without a login, the favorite was set and showed with `favorites=true`, `tag=main` gave `422`, and the tags came in seed order. Each broken rule made 1 to 4 tests fail.
