"""Rate limits (9.4): the limiter itself, the client IP, and the three endpoints."""

from starlette.requests import Request

from app.services.rate_limit import RateLimiter, client_ip
from tests.test_auth import PASSWORD, login, register
from tests.test_recipes import login_as


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def request_with(headers=None, host="10.0.0.1"):
    raw = [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()]
    return Request({"type": "http", "headers": raw, "client": (host, 1234)})


# --- the limiter ------------------------------------------------------------------


def test_the_limit_is_allowed_and_the_next_hit_waits_for_the_window():
    clock = FakeClock()
    limiter = RateLimiter(limit=3, window_seconds=60, clock=clock)

    assert [limiter.hit("a") for _ in range(3)] == [None, None, None]
    clock.now += 20
    assert limiter.hit("a") == 40


def test_keys_are_counted_apart():
    limiter = RateLimiter(limit=1, window_seconds=60, clock=FakeClock())

    assert limiter.hit("a") is None
    assert limiter.hit("b") is None
    assert limiter.hit("a") is not None


def test_a_new_window_starts_from_zero():
    clock = FakeClock()
    limiter = RateLimiter(limit=1, window_seconds=60, clock=clock)
    limiter.hit("a")

    clock.now += 60

    assert limiter.hit("a") is None
    assert limiter.hit("a") == 60


def test_finished_windows_are_dropped():
    clock = FakeClock()
    limiter = RateLimiter(limit=1, window_seconds=60, clock=clock)
    limiter.hit("a")
    clock.now += 61

    limiter.hit("b")

    assert set(limiter._windows) == {"b"}


# --- the client IP --------------------------------------------------------------


def test_the_ip_is_the_last_forwarded_entry_which_a_client_cannot_fake():
    request = request_with({"X-Forwarded-For": "1.1.1.1, 2.2.2.2, 203.0.113.7"})

    assert client_ip(request) == "203.0.113.7"


def test_without_the_header_the_ip_is_the_sockets_address():
    assert client_ip(request_with(host="192.0.2.5")) == "192.0.2.5"


# --- the endpoints --------------------------------------------------------------


def from_ip(ip):
    return {"X-Forwarded-For": f"6.6.6.6, {ip}"}


def test_the_11th_login_from_one_ip_gets_429_and_another_ip_still_works(client):
    register(client)
    for _ in range(10):
        response = client.post(
            "/api/auth/login", json={"email": "ana@example.com", "password": "wrong pass"}, headers=from_ip("203.0.113.1")
        )
        assert response.status_code == 401

    blocked = client.post(
        "/api/auth/login", json={"email": "ana@example.com", "password": PASSWORD}, headers=from_ip("203.0.113.1")
    )
    assert blocked.status_code == 429
    assert blocked.json() == {"detail": "Too many tries. Please wait a minute and try again."}
    assert 1 <= int(blocked.headers["Retry-After"]) <= 60

    other = client.post(
        "/api/auth/login", json={"email": "ana@example.com", "password": PASSWORD}, headers=from_ip("203.0.113.2")
    )
    assert other.status_code == 200


def test_the_11th_register_from_one_ip_gets_429_and_creates_no_account(client):
    for n in range(10):
        response = client.post(
            "/api/auth/register", json={"email": f"user{n}@example.com", "password": PASSWORD}, headers=from_ip("203.0.113.1")
        )
        assert response.status_code == 201

    blocked = client.post(
        "/api/auth/register", json={"email": "late@example.com", "password": PASSWORD}, headers=from_ip("203.0.113.1")
    )
    assert blocked.status_code == 429
    assert login(client, "late@example.com").status_code == 401


def test_register_and_login_are_counted_apart(client):
    for n in range(10):
        register(client, f"user{n}@example.com")

    assert login(client, "user0@example.com").status_code == 200


def test_the_21st_question_gets_429_without_calling_n8n_and_another_user_can_ask(client, fake_n8n):
    ana = login_as(client, "ana@example.com")
    bo = login_as(client, "bo@example.com")
    for _ in range(20):
        assert client.post("/api/ask", json={"question": "soup?"}, headers=ana).status_code == 200

    blocked = client.post("/api/ask", json={"question": "more soup?"}, headers=ana)

    assert blocked.status_code == 429
    assert blocked.json() == {"detail": "You've asked a lot of questions. Please try again later."}
    assert "Retry-After" in blocked.headers
    assert "more soup?" not in fake_n8n.questions
    assert client.post("/api/ask", json={"question": "soup?"}, headers=bo).status_code == 200


def test_a_visitor_asking_gets_401_not_429(client):
    assert client.post("/api/ask", json={"question": "soup?"}).status_code == 401
