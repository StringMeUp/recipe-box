# Rate limits in memory

**Decision (26 Dec):** a small limiter of our own, in memory: 10 a minute per IP for login and register, 20 an hour per user for Ask.
**Why:** stops password guessing and spending Claude credit in a loop, with no new library. One API instance, so memory is enough. The client IP is the last `X-Forwarded-For` entry, checked live.

[[9.4 Rate limits]] · [[Home]]
