# Step 9.4: Rate limits: plan

The step has one commit for everything below.

1. **Limiter**
   - `app/services/rate_limit.py`: a `RateLimiter(limit, window_seconds, clock)` with `hit(key)` that returns the seconds to wait or `None`; `client_ip(request)`; one limiter for login, register and ask; dependencies that raise `429` with `Retry-After`.
   - `tests/test_rate_limit.py`: the limiter with a fake clock, and `client_ip`.
2. **Endpoints**
   - Dependencies on `register`, `login` and `ask` (ask: after `get_current_user`, keyed by user id).
   - autouse fixture in `conftest.py` that clears the limiters.
   - Endpoint tests in `test_auth.py` and `test_ask.py`.
3. **Frontend tests**
   - `429` message on Login, Register and Ask.
4. **Docs**
   - `tech-stack.md`, roadmap (new 9.4, renumbered 9.5 and 9.6, "If time runs short"), README.
   - Note the 06:00 cloud import run from 9.3 in `validation.md`.
5. **Checks and commit**
   - `validation.md`, `/ui-check` locally, tick, ✅ on 9.4.
   - Commit: "Limit login, register and Ask requests"
