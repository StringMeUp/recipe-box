# Step 8.1: Embedding endpoint and pgvector: validation

Run with `docker compose up -d --wait`, `.venv` active in `backend/`, and the backend running for the live checks.

```bash
git diff --name-only main...HEAD
pytest -v
python -m scripts.memory_check
```

- [x] The diff lists only `specs/`, `README.md`, `.gitignore`, `docker-compose.yml`, `.github/workflows/ci.yml`, `backend/requirements.txt`, `backend/app/`, `backend/alembic/versions/`, `backend/scripts/` and `backend/tests/`
- [x] The memory check passes: the container isn't killed and its peak is at most 400 MB (both peaks written down below)
- [x] `pytest` passes, the new tests included, without downloading the model
- [x] Each of these makes a test fail when broken on purpose (then put back): a prefix left out, the vectors returned in reverse, the key check removed
- [x] After the image switch, the local `recipes` database still has the same number of recipes and users as before, and the Postgres log shows no collation warning
- [x] `alembic downgrade 0002` then `alembic upgrade head` on `recipes` works, and existing recipes have `embedding` null
- [x] Against the running backend with the real model: `POST /api/embeddings` returns 768 numbers per text; a wrong key gives `401`; the question "a quick chicken dinner" is closer (cosine) to a chicken recipe's text than to a dessert's
- [x] `npm test` and `npm run build` in `frontend/` still pass
- [x] `/ui-check` runs clean at desktop and phone width: every page, login and logout, no console errors and no unexpected `4xx` or `5xx`

The first memory check failed (container peak 448 MB, not killed); after tuning onnxruntime with the user's agreement (see `requirements.md`), it passed: **container peak 361 MB, backend process peak 411 MB**, not killed, all 50 recipes and 10 questions embedded. Docker here is ARM Linux; Render is x86. The 50 recipes came from 12 manual runs of the local import workflow (16 → 52 recipes). The image switch kept 52 recipes and 5 users, and `vector` 0.8.7 is available. `pytest`: 188 tests pass, also with `backend/.models` moved away and `HF_HUB_OFFLINE=1`. The live endpoint check ran a second backend on port 8002 with a throwaway ingest key, so `.env` wasn't read: 768 numbers per text, `401` for a wrong key, "a quick chicken dinner" 0.633 against Chicken Handi and 0.462 against a chocolate gâteau. `/ui-check` covered every page at both widths, plus register, log in and log out; the only non-2xx requests were the expected `404`s on `/recipes/999999`. Imported recipe 82 (Kransekake) shows "▢" as some numbered steps: TheMealDB's text contains that character, and the import keeps it as it is. That isn't caused by this step. Afterward the UI check users were deleted with `email LIKE 'ui-check-%@example.com'`, which also removed 4 older accounts left over from earlier UI checks; none owned recipes.
