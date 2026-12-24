# Step 1.7: Tests in CI: requirements

- **Branch:** `feature/phase-1-7-ci`

## Context
Tests run only on the Mac so far. The constitution wants GitHub Actions to run them on every pull request, so a broken change is seen before it's merged. Deploying from CI comes later, in step 9.2.

## In scope
- `.github/workflows/ci.yml`, run on every pull request and on every push to `main`, with two jobs that run in parallel:
  - **backend:** Python 3.13, `pip install -r requirements.txt`, then `pytest`, against a Postgres 17 service container
  - **frontend:** Node 24, `npm ci`, `npm test`, then `npm run build`
- `backend/tests/test_config.py`: the empty-`CORS_ORIGINS` test removes the variable first. It only skipped `.env`, so it failed wherever `CORS_ORIGINS` is a real variable, as in CI. Found by running the tests with CI's settings on the Mac.
- README: the Tests section says what CI runs, and `.github/` no longer says "from step 1.7".

## Out of scope
- Lint (`oxlint`) in CI, per the user's choice.
- Deploy hooks, waiting for Render and the health check (step 9.2).
- Branch protection rules on GitHub: the user sets them by hand if wanted.

## Decisions
- **The Postgres service creates `recipes_test` directly** (`POSTGRES_DB: recipes_test`), because a service container can't mount the local init script. `DATABASE_URL` still names `recipes`; `conftest.py` swaps the name to `recipes_test`, so tests never touch `recipes`, as locally.
- **No `.env` in CI.** `DATABASE_URL` and `CORS_ORIGINS` are set as job environment variables; the settings already let real variables win.
- **Versions match the README:** Python 3.13 and Node 24, the versions it tells people to install (the Mac has Node 26, which also works), with pip and npm caches keyed on `requirements.txt` and `package-lock.json`.
- **Read-only token:** `permissions: contents: read`, since the workflow only reads the code.
- **A second push to the same pull request cancels the older run** (`concurrency`), to save minutes.
