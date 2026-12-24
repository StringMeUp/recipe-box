# Step 4.2: List, filters and favorites API: validation

Run with `docker compose up -d --wait` running and `.venv` active in `backend/`.

```bash
git diff --name-only main...HEAD
pytest -v
uvicorn app.main:app --reload
```

- [ ] The diff lists only `specs/`, `README.md`, `backend/app/` and `backend/tests/`
- [ ] `pytest` passes, the new filter, favorite and tag tests included
- [ ] Each of these makes a test fail when broken on purpose (then put back): the `mine` owner condition, the `favorites` user condition, `total` counting only the page, `offset` ignored, the unknown tag check for `tag`
- [ ] With the server running: the README's `curl` examples for a filter, a favorite and the tags give the answers shown
- [ ] `/docs` lists `GET /api/tags`, `PUT /api/recipes/{id}/favorite` and the six list parameters
- [ ] A test run leaves no rows behind in `recipes_test` and doesn't touch `recipes`
