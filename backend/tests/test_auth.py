from datetime import UTC, datetime, timedelta

import jwt
import pytest
from sqlalchemy import delete, select

from app.config import get_settings
from app.models import User

PASSWORD = "correct horse"


def register(client, email="ana@example.com", password=PASSWORD):
    return client.post("/api/auth/register", json={"email": email, "password": password})


def login(client, email="ana@example.com", password=PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def me(client, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return client.get("/api/auth/me", headers=headers)


def token_for(user_id, secret=None, expires_in=timedelta(hours=1)):
    """A token built here, not by the app, to test how the app reads tokens."""
    now = datetime.now(UTC)
    payload = {"sub": str(user_id), "iat": now, "exp": now + expires_in}
    return jwt.encode(payload, secret or get_settings().jwt_secret, algorithm="HS256")


# --- register ---


def test_register_returns_the_new_user_without_the_password(client):
    response = register(client)

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "email"}
    assert body["email"] == "ana@example.com"


def test_register_saves_a_lower_case_email_and_an_argon2_hash(client, db):
    register(client, email="  Ana@Example.COM ")

    user = db.scalars(select(User)).one()
    assert user.email == "ana@example.com"
    assert user.password_hash.startswith("$argon2")
    assert PASSWORD not in user.password_hash


@pytest.mark.parametrize("second_email", ["ana@example.com", "ANA@example.com"])
def test_register_with_a_taken_email_gives_409(client, second_email):
    register(client)

    response = register(client, email=second_email)

    assert response.status_code == 409


@pytest.mark.parametrize(
    "email, password",
    [
        ("not-an-email", PASSWORD),
        ("ana@example.com", "x" * 7),
        ("ana@example.com", "x" * 129),
    ],
)
def test_register_with_invalid_input_gives_422(client, email, password):
    assert register(client, email=email, password=password).status_code == 422


@pytest.mark.parametrize("password", ["x" * 8, "x" * 128])
def test_register_accepts_a_password_at_the_limits(client, password):
    assert register(client, password=password).status_code == 201


# --- log in ---


def test_login_returns_a_bearer_token(client):
    register(client)

    response = login(client)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    claims = jwt.decode(
        body["access_token"], get_settings().jwt_secret, algorithms=["HS256"]
    )
    assert claims["exp"] - claims["iat"] == 24 * 60 * 60


@pytest.mark.parametrize(
    "email, password",
    [("ana@example.com", "wrong password"), ("ben@example.com", PASSWORD)],
)
def test_login_with_wrong_email_or_password_gives_the_same_401(client, email, password):
    register(client)

    response = login(client, email=email, password=password)

    assert response.status_code == 401
    assert response.json() == {"detail": "Incorrect email or password"}


def test_login_ignores_letter_case_in_the_email(client):
    register(client)

    assert login(client, email="Ana@Example.com").status_code == 200


# --- me and the login check ---


def test_me_returns_the_logged_in_user(client):
    user_id = register(client).json()["id"]
    token = login(client).json()["access_token"]

    response = me(client, token)

    assert response.status_code == 200
    assert response.json() == {"id": user_id, "email": "ana@example.com"}


def test_me_without_a_token_gives_401(client):
    response = me(client)

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_with_an_expired_token_gives_401(client):
    user_id = register(client).json()["id"]

    response = me(client, token_for(user_id, expires_in=timedelta(seconds=-1)))

    assert response.status_code == 401


def test_me_with_a_token_signed_by_another_secret_gives_401(client):
    user_id = register(client).json()["id"]

    response = me(client, token_for(user_id, secret="someone-elses-secret-that-is-32-bytes-long"))

    assert response.status_code == 401


def test_me_with_a_malformed_token_gives_401(client):
    assert me(client, "not-a-jwt").status_code == 401


def test_me_for_a_deleted_user_gives_401(client, db):
    user_id = register(client).json()["id"]
    token = login(client).json()["access_token"]
    db.execute(delete(User).where(User.id == user_id))

    assert me(client, token).status_code == 401
