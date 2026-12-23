import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.database import get_db
from app.main import app


def _test_database_url() -> str:
    url = get_settings().database_url
    database, _, _ = url.rpartition("/")
    return f"{database}/recipes_test"


test_engine = create_engine(_test_database_url())
TestSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)


def _override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.pop(get_db, None)


class _BrokenSession:
    """Stands in for a Session whose connection to Postgres has failed.

    A real broken connection only raises once a query is attempted, not when
    the Session object is created, so execute() raises here instead of
    _override_broken_get_db itself.
    """

    def execute(self, *args, **kwargs):
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    def close(self):
        pass


def _override_broken_get_db():
    db = _BrokenSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client_with_broken_db():
    app.dependency_overrides[get_db] = _override_broken_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.pop(get_db, None)
