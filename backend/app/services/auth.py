import secrets
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import User

ALGORITHM = "HS256"
TOKEN_LIFETIME = timedelta(hours=24)

password_hash = PasswordHash.recommended()  # Argon2
# auto_error=False: a missing header reaches get_current_user, which answers 401.
bearer = HTTPBearer(auto_error=False)
# The import's key. Also auto_error=False, so a missing key is our own 401.
ingest_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


class EmailTakenError(Exception):
    pass


def normalize_email(email: str) -> str:
    return email.strip().lower()


def register_user(db: Session, email: str, password: str) -> User:
    user = User(email=normalize_email(email), password_hash=password_hash.hash(password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        # The unique constraint decides, so two registrations at once can't both win.
        if error.orig.diag.constraint_name == "users_email_key":
            raise EmailTakenError from error
        raise
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    """The user with this email and password, or None if either is wrong."""
    user = db.scalars(select(User).where(User.email == normalize_email(email))).first()
    if user is None or not password_hash.verify(password, user.password_hash):
        return None
    return user


def create_access_token(user: User) -> str:
    now = datetime.now(UTC)
    payload = {"sub": str(user.id), "iat": now, "exp": now + TOKEN_LIFETIME}
    return jwt.encode(payload, get_settings().jwt_secret, algorithm=ALGORITHM)


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not logged in, or the login has expired",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    """The login check: endpoints that need a login depend on this."""
    if credentials is None:
        raise _unauthorized()
    return _user_from_token(db, credentials.credentials)


def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User | None:
    """For open endpoints: None for a visitor, the user for a valid token.

    A wrong or expired token still gives 401, so the frontend learns that
    the login has expired instead of silently showing the visitor's view.
    """
    if credentials is None:
        return None
    return _user_from_token(db, credentials.credentials)


def require_ingest_key(key: str | None = Depends(ingest_key_header)) -> None:
    """The key check for the import: only n8n knows INGEST_API_KEY."""
    expected = get_settings().ingest_api_key
    # compare_digest takes the same time however many characters match, so the
    # key can't be guessed one character at a time. Bytes, because it refuses
    # non-ASCII text.
    if key is None or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing or wrong API key")


def _user_from_token(db: Session, token: str) -> User:
    try:
        # Checks the signature and the expiry; both claims must be present.
        payload = jwt.decode(
            token,
            get_settings().jwt_secret,
            algorithms=[ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError):
        raise _unauthorized() from None
    user = db.get(User, user_id)
    if user is None:  # deleted since the token was issued
        raise _unauthorized()
    return user
