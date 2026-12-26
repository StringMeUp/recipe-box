# Step 9.4: Rate limits: requirements

## Context
The live API is public by design, because the browser calls it. Nothing stops a script from guessing passwords on login, creating accounts in a loop, or sending questions to "Ask", where each one costs prepaid Claude credit. This step adds simple limits and an HTTP `429` answer, and the pages show it. You decided on 26 Dec to put this before CI deploys, so "Deploy from CI" becomes 9.5 and "Remote MCP server" becomes 9.6.

## Scope in
- **Limits:**
  - `POST /api/auth/login`: 10 requests a minute per client IP
  - `POST /api/auth/register`: 10 requests a minute per client IP, counted apart from login
  - `POST /api/ask`: 20 questions an hour per logged-in user
- **Over the limit:** `429 {"detail": "..."}` with a `Retry-After` header (seconds until the window ends). The request does nothing else: no password check, no account, no call to n8n.
  - login and register: `"Too many tries. Please wait a minute and try again."`
  - ask: `"You've asked a lot of questions. Please try again later."`
- **Limiter:** `backend/app/services/rate_limit.py`, about 30 lines, no new dependency. A fixed window per key (`key → (window start, count)`) in memory, with a lock because the endpoints run in a thread pool. Expired keys are dropped as it goes, so memory doesn't grow. Each endpoint uses it through a FastAPI dependency.
- **Client IP:** the **last** entry of `X-Forwarded-For`, which Render's proxy appends. A client can write fake entries before it, but not after it. With no header (locally, in tests), it's the socket's address.
- **Frontend:** no code change. `services/api.js` already shows a string `detail` as the error message, and the login, register and Ask pages show that message. Tests prove it for `429`.
- **Tests:**
  - backend: the limiter with a fake clock (under the limit, over it, a new window); the 11th login from one IP gets `429` with `Retry-After` while another IP still works; register the same; the 21st question gets `429` without calling n8n, and another user still can ask; the IP taken from the last `X-Forwarded-For` entry. An autouse fixture clears the limits between tests.
  - frontend: login, register and Ask show the `429` message
- **Docs:** `tech-stack.md` (the API's `429`s, the limits in "Access"); the roadmap gets the new 9.4 and is renumbered; README notes the limits.

## Scope out
- Limits on other endpoints (reading is open and cheap; writing needs a login)
- Shared counts across several instances or restarts (Redis and the like): there's one free instance, and losing the counts when it sleeps is fine
- Locking an account after failed logins; CAPTCHAs

## Decisions
- **You chose:** your own small limiter instead of `slowapi`, 10 a minute for auth and 20 an hour for Ask, and messages that say what to do.
- **Every request counts,** not only failed ones. That's simpler, and 10 a minute is plenty for a person.
- **The last `X-Forwarded-For` entry:** Render's own docs say nothing about it. Community reports say Render appends to the header and doesn't remove what the client sent, so the first entry can be faked. If the last entry turned out to be an internal Render address, everyone would share one count. It's checked on the live API after you merge and deploy (see `validation.md`).
- **The message comes from the API,** so the frontend needs no new code. That matches how 401 and 409 are shown already.

## Secrets you set
None.
