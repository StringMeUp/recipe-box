# Step 3.1: Login API: requirements

## Context
The first endpoints that use the database. Users register, log in and ask who they are. Later steps protect their endpoints with the same login check: recipes (4.1), favorites (4.2) and "Ask" (8.1). The login pages come in 3.2.

## Scope in
- `POST /api/auth/register`: body `{email, password}`. `201 {id, email}`, `409` when the email exists, `422` for an invalid email or a password outside 8–128 characters.
- `POST /api/auth/login`: body `{email, password}`. `200 {"access_token": "...", "token_type": "bearer"}`, `401` for a wrong email or password, with the same message for both.
- `GET /api/auth/me`: `200 {id, email}` for the logged-in user.
- The login check, `get_current_user`, as a FastAPI dependency. It answers `401` with `WWW-Authenticate: Bearer` when the token is missing, malformed, signed with another secret or expired, or its user no longer exists.
- Passwords are hashed with Argon2 (`pwdlib`) and never stored, logged or returned in plain text.
- Tokens: a JWT (PyJWT) signed with `JWT_SECRET` (HS256). `sub` holds the user's id, and it expires after 24 hours.
- Emails are trimmed and lower-cased before they are saved or looked up, so `Ana@Example.com` and `ana@example.com` are one account.
- `JWT_SECRET` is a required setting: the backend refuses to start without it. CI sets a test value.
- Files: `schemas/auth.py`, `services/auth.py` (hashing, tokens, register, log in, `get_current_user`), `routers/auth.py` (thin).
- Tests, each with its rows rolled back afterward:
  - register: success without the password in the answer, a lower-cased email and a hashed password, a duplicate (also in other letter case) giving `409`, and an invalid email or a password that's too short or too long giving `422`
  - log in: success, a wrong password, an unknown email, and an upper-case email that still works
  - `me`: with a valid token, and `401` for no token, an expired token, a token signed with another secret, and a token whose user was deleted
  - a missing `JWT_SECRET` stops the settings from loading
- Also in the spec commit: `tech-stack.md` adds `email-validator` and the 128-character maximum, and `CLAUDE.md` gets two rules agreed after 2.2 (no CI box in `validation.md`; leftovers go into the next spec commit).

## Scope out
- The login and register pages and log out (3.2)
- Protecting recipe endpoints (4.1), favorites (4.2), rate limiting, refresh tokens, password reset

## Decisions
- Email addresses are checked with Pydantic's `EmailStr`, which needs `email-validator`. (User's choice)
- `JWT_SECRET` has no default, so a forgotten variable can't make tokens forgeable. (User's choice)
- Passwords are at most 128 characters, because Argon2 is deliberately slow and a huge password would tie up the server. Log in uses the same maximum, so it returns `422` for an over-long password. (User's choice)
- A duplicate email is caught by the database's unique constraint, not checked first. Two registrations at the same moment then can't both succeed.
- The token is read with FastAPI's `HTTPBearer`, so the `/docs` page has an "Authorize" box to paste a token into.
- In tests, the API uses the same rolled-back session as the `db` fixture, so a registration doesn't stay in `recipes_test`.
