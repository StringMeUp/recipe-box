# Step 3.1: Login API: validation

Run with `docker compose up -d --wait` running and `.venv` active in `backend/`.

```bash
git diff --name-only main...HEAD
pip install -r requirements.txt && pytest -v
uvicorn app.main:app --reload
```

- [x] The diff lists only `specs/`, `CLAUDE.md`, `README.md`, `.github/workflows/ci.yml`, `backend/requirements.txt`, `backend/app/` and `backend/tests/`. Also `.env.example`: its local `JWT_SECRET` was lengthened to 32+ characters, because PyJWT warns about shorter keys
- [x] `pytest` passes, the new auth tests included
- [x] Each of these makes a test fail when broken on purpose (then put back): hashing, the token's expiry check, the signature check, lower-casing the email
- [x] With the server running: register, log in and `GET /api/auth/me` with the token work with `curl`, and `me` without a token gives `401`
- [x] In `psql`, the registered user's `password_hash` starts with `$argon2` and the password appears nowhere
- [x] Without `JWT_SECRET`, `uvicorn` stops with an error naming it
- [x] `/docs` lists the three endpoints, and "Authorize" accepts a token that makes `me` work (checked through the OpenAPI schema's `HTTPBearer` scheme, which drives that button; not clicked in a browser)
- [x] A test run leaves no rows behind in `recipes_test` and doesn't touch `recipes`
