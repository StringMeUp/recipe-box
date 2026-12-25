# Step 8.1: Embedding endpoint and pgvector: requirements

## Context
Phase 8 builds hybrid RAG run by n8n (see Principle 1 in `mission.md`). This first step gives n8n what it needs from the app: a keyed endpoint that turns texts into vectors with nomic-embed-text v1.5, and a place to store them, a `vector(768)` column in Postgres with pgvector. Nothing writes the column yet (8.2), and nothing searches it yet (8.3). Because the API must later fit Render's 512 MB with the model loaded, a memory check comes before any database change.

## Scope in
- **Memory check, first, before the migration.** `backend/scripts/memory_check.py` builds a throwaway Linux image of the backend (`python:3.13-slim`, the model downloaded during the build) and runs it with `--memory=512m --memory-swap=512m`. Against it, it embeds 50 recipes from the local API in batches of 5, then 10 questions one at a time. It reports the container's peak (cgroup `memory.peak`, file cache included), the Python process's own peak (`VmHWM`) and whether the container was killed. It fails if the container is killed or the container peak is above 400 MB. **If it fails, the build stops and the user is told.** The local database has 16 recipes, so before the check the local n8n import webhook is called until there are at least 50.
- **`POST /api/embeddings`** (ingest key), as in `tech-stack.md`: body `{"texts": [...], "kind": "document" | "query"}`, 1–16 texts of 1–8000 characters; `200 {"embeddings": [[768 numbers], ...]}` in the same order; `401` for a wrong or missing key; `422` for a bad body.
  - The backend puts `search_document: ` or `search_query: ` before each text, because `fastembed` doesn't.
  - The model is `nomic-ai/nomic-embed-text-v1.5-Q`, loaded from `backend/.models/` on the first call and kept. It's never downloaded at request time: if it's missing, the answer is `503` with how to download it.
- **Model download at build time:** `python -m scripts.download_model`, run from `backend/`, puts the model in `backend/.models/` (gitignored). Render's build command will run it in 9.1.
- **`fastembed` 0.10.0** and what it pulls in, in `requirements.txt`.
- **pgvector:** Postgres switches to `pgvector/pgvector:0.8.7-pg17-trixie` in `docker-compose.yml` and in CI. It's the same Postgres 17 on the same Debian 13 as today's `postgres:17`, so the local volume, with its recipes and users, is kept.
- **Migration `0003`:** `CREATE EXTENSION IF NOT EXISTS vector`, the nullable `recipes.embedding vector(768)`, and an HNSW index with `vector_cosine_ops`. The downgrade removes all three.
- **Tests,** with a fake model, so neither CI nor `pytest` downloads it:
  - both prefixes reach the model, and the vectors come back in the order of the texts, 768 numbers each
  - the limits: 0 or 17 texts, an empty text, a text of 8001 characters, an unknown `kind`
  - a wrong or missing key gives `401` and doesn't reach the model
  - a missing model gives `503`
  - the migration: the extension, the column's type `vector(768)` and that it's nullable, the HNSW cosine index; a 768-number vector can be saved, and one of another length can't
- **README:** the pgvector image (with the command that keeps the data), the model download, a `curl` for the endpoint, and how to run the memory check.

## Scope out
- Writing embeddings, the webhook call after a save and the `n8n_rag` role (8.2)
- Searching vectors, and the Ask agent (8.3); the Ask API and page (8.4)
- Render's build command and the check that Render offers `vector` (9.1)
- Mapping `embedding` in the SQLAlchemy model: the backend never reads it, and 8.2 clears it with one `UPDATE`

## Decisions
- **The user chose:** the 50 recipes come from running the local import (real recipe texts, and a fuller database for 8.3); the 400 MB limit applies to the container's peak, the strictest number, and the process's peak is reported next to it.
- The memory check runs the real backend (`uvicorn app.main:app`), so FastAPI, SQLAlchemy and the model are all counted, as on Render. The "10 questions" are embedded as queries, since there's no Ask until 8.4. The image is built from a temporary folder holding only `requirements.txt`, `app/` and `scripts/`, so no Dockerfile or `.dockerignore` stays in the repository, and `.venv` and `.models` aren't sent to Docker. Docker on the Mac is ARM Linux and Render is x86 Linux; the numbers are close but not identical, which the hand-over will say.
- The prefixes are added in `services/embeddings.py`, above the model, and the fake replaces only the model. So a test sees exactly what the real model would get, and it fails if a prefix is missing or wrong. In Kotlin terms: the model is an interface injected through FastAPI's `Depends`, and the test swaps the implementation, like a fake repository in a ViewModel test.
- The model is loaded on the first call, not at start-up, so the health check and the other endpoints don't wait for it or need it. A lock makes sure two first calls at once load it only once.
- **Added during the build, with the user's agreement:** the first memory check failed with a 448 MB container peak (not killed). The user chose to tune onnxruntime and check again, so the model is loaded with `threads=1`, `enable_cpu_mem_arena=False` and `max_batch_tokens=512`. The second check passed with 361 MB (process peak 411 MB). The vectors didn't change: the same test texts gave the same similarities to four decimals.
- Requests are capped at 16 texts of 8000 characters to bound the memory of one call; n8n sends batches of 10. `fastembed`'s limit on tokens per batch is lowered to 512 (see above).
- pgvector 0.8.7 instead of the new 1.0.0: the step uses only `vector`, HNSW and cosine distance, which every 0.8 version has, and a managed host like Render is more likely to run 0.8 than a brand-new major.
- No `pgvector` Python package (as in `tech-stack.md`): the migration uses plain SQL, and the tests read the column's type from Postgres.
- The spec folder uses today's date (25 Dec), the day it was written.
