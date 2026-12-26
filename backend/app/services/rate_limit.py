"""Rate limits (step 9.4): a few requests per window, counted in memory.

The live API is a single instance, so a dict is enough. The counts are lost
when it restarts or falls asleep, which only makes the limits a little kinder.
"""

import math
import threading
import time

from fastapi import Depends, HTTPException, Request, status

from app.models import User
from app.services.auth import get_current_user

TOO_MANY_TRIES = "Too many tries. Please wait a minute and try again."
TOO_MANY_QUESTIONS = "You've asked a lot of questions. Please try again later."


class RateLimiter:
    """Allows `limit` hits per key in each fixed window of `window_seconds`."""

    def __init__(self, limit: int, window_seconds: int, clock=time.monotonic):
        self.limit = limit
        self.window_seconds = window_seconds
        self.clock = clock
        self._windows: dict[str, tuple[float, int]] = {}  # key -> (window start, count)
        # The endpoints are plain defs, which FastAPI runs on several threads at once.
        self._lock = threading.Lock()

    def hit(self, key: str) -> int | None:
        """Counts one request. Returns None if allowed, else the seconds to wait."""
        now = self.clock()
        with self._lock:
            # Drop finished windows as we go, so the dict doesn't keep growing.
            self._windows = {k: w for k, w in self._windows.items() if now - w[0] < self.window_seconds}
            start, count = self._windows.get(key, (now, 0))
            if count >= self.limit:
                return max(1, math.ceil(start + self.window_seconds - now))
            self._windows[key] = (start, count + 1)
            return None

    def clear(self) -> None:
        with self._lock:
            self._windows.clear()


login_limiter = RateLimiter(limit=10, window_seconds=60)
register_limiter = RateLimiter(limit=10, window_seconds=60)
ask_limiter = RateLimiter(limit=20, window_seconds=3600)


def client_ip(request: Request) -> str:
    """The caller's address.

    Render's proxy appends the address it saw to X-Forwarded-For. A client can
    put fake entries before it, but not after it, so the last entry is used.
    """
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[-1].strip()
    return request.client.host if request.client else "unknown"


def _check(limiter: RateLimiter, key: str, message: str) -> None:
    wait = limiter.hit(key)
    if wait is not None:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, message, headers={"Retry-After": str(wait)})


def limit_login(request: Request) -> None:
    _check(login_limiter, client_ip(request), TOO_MANY_TRIES)


def limit_register(request: Request) -> None:
    _check(register_limiter, client_ip(request), TOO_MANY_TRIES)


def limit_ask(user: User = Depends(get_current_user)) -> None:
    _check(ask_limiter, str(user.id), TOO_MANY_QUESTIONS)
