# Step 3.1: Login API: plan

1. **Login API with tests**
   - `requirements.txt`: add `PyJWT`, `pwdlib[argon2]` and `email-validator`, pinned.
   - `config.py`: required `jwt_secret`. `test_config.py` passes it, and tests that settings without it don't load. `ci.yml` sets `JWT_SECRET` to a test value.
   - `schemas/auth.py`, `services/auth.py`, `routers/auth.py`, and the router included in `main.py`.
   - `conftest.py`: the `client` fixture uses the `db` fixture's session, so its changes are rolled back.
   - `tests/test_auth.py`: the cases in `requirements.md`. Check that the important ones can fail: skip the hashing, skip the expiry check, accept any secret.
   - README: the backend needs `JWT_SECRET` in `.env`, and a short "try it with curl" example.
   - Commit: "Add register, log in and me endpoints"

2. **Wrap-up**
   - Tick `validation.md` and 3.1 in the roadmap.
   - Commit: "Mark step 3.1 done"
