from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.main import app
from app.services.n8n import get_n8n
from app.services.rate_limit import ask_limiter, login_limiter, register_limiter

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def _test_database_url() -> str:
    url = get_settings().database_url
    database, _, _ = url.rpartition("/")
    return f"{database}/recipes_test"


test_engine = create_engine(_test_database_url())


def alembic_config() -> Config:
    """Alembic's config from alembic.ini, pointed at recipes_test instead of recipes."""
    config = Config(str(ALEMBIC_INI))
    config.set_main_option("sqlalchemy.url", _test_database_url())
    return config


@pytest.fixture(scope="session")
def migrated_db():
    """Builds recipes_test from the migrations, once per test run.

    Going down to empty first gives every run a clean schema and runs each
    downgrade(), so a broken downgrade fails the tests too.
    """
    config = alembic_config()
    command.downgrade(config, "base")
    command.upgrade(config, "head")


@pytest.fixture
def db(migrated_db):
    """A session whose changes are all rolled back after the test.

    The outer transaction is never committed. The session works in savepoints
    inside it, so even session.commit() is undone when the test ends.
    """
    connection = test_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


class FakeN8n:
    """Stands in for the n8n client: counts the calls instead of calling n8n.

    For "Ask", a test sets agent_answer (an AgentAnswer, or None for a failing n8n);
    questions records what was asked.
    """

    def __init__(self):
        self.embedding_starts = 0
        self.agent_answer = None
        self.questions = []

    def start_embedding(self):
        self.embedding_starts += 1

    def ask(self, question):
        self.questions.append(question)
        return self.agent_answer


@pytest.fixture(autouse=True)
def fake_n8n():
    """Every test gets the fake, so no test can reach a real n8n."""
    fake = FakeN8n()
    app.dependency_overrides[get_n8n] = lambda: fake
    yield fake
    app.dependency_overrides.pop(get_n8n, None)


@pytest.fixture(autouse=True)
def fresh_rate_limits():
    """Every test starts with no requests counted (step 9.4)."""
    for limiter in (login_limiter, register_limiter, ask_limiter):
        limiter.clear()


@pytest.fixture
def client(db):
    """The API, using the test's rolled-back session instead of a real one."""
    app.dependency_overrides[get_db] = lambda: db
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
