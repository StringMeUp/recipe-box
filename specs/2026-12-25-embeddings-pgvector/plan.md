# Step 8.1: Embedding endpoint and pgvector: plan

The step has one commit for everything below. No database change happens before group 2 has passed.

1. **Embedding endpoint with tests**
   - `requirements.txt`: `fastembed==0.10.0` and its dependencies; `.gitignore`: `backend/.models/`.
   - `backend/app/services/embeddings.py`: the model name, the folder, the prefixes, the lazily loaded `fastembed` model behind a `get_embedder` dependency, and `503` when the model is missing.
   - `backend/app/schemas/embedding.py`, `backend/app/routers/embeddings.py` (ingest key), registered in `main.py`.
   - `backend/scripts/download_model.py`; run it once locally.
   - `backend/tests/test_embeddings.py` with a fake model: the cases in `requirements.md`.
   - Check that the important tests can fail: a prefix left out, the vectors reversed, the key check removed.

2. **Memory check (stop here if it fails)**
   - Call the local import webhook until the database has at least 50 recipes.
   - `backend/scripts/memory_check.py`: build the throwaway image, run it with 512 MB, embed 50 recipes in batches of 5 and 10 questions, report the container peak, the process peak and whether it was killed, then remove the container and image.
   - Run it. If the container is killed or peaks above 400 MB: stop, don't start group 3, and report the numbers to the user.

3. **pgvector and the migration with tests**
   - `docker-compose.yml` and `.github/workflows/ci.yml`: `pgvector/pgvector:0.8.7-pg17-trixie`. Recreate the local container on the same volume.
   - `backend/alembic/versions/0003_recipe_embeddings.py`: the extension, the column and the index, with a downgrade.
   - Tests in `backend/tests/test_schema.py`: the cases in `requirements.md`.
   - Run `alembic upgrade head` on `recipes`.

4. **Docs and checks**
   - README: status line, the pgvector image, the model download, the endpoint, and the memory check with its result.
   - Run `validation.md`; tick what passes; ✅ on 8.1 in the roadmap.
   - Commit: "Add the embedding endpoint and pgvector"
