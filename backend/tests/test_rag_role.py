"""n8n/rag-role.sql: n8n's role reads recipes and writes only their embedding (8.2)."""

from pathlib import Path

import pytest
from sqlalchemy import text
from sqlalchemy.exc import ProgrammingError

SCRIPT = Path(__file__).resolve().parents[2] / "n8n" / "rag-role.sql"


@pytest.fixture
def as_n8n(db):
    """Runs the script on recipes_test, then acts as n8n_rag on the same connection.

    SET ROLE makes Postgres check n8n_rag's rights, so no password is needed.
    Everything, the grants included, is rolled back after the test; only the
    role itself stays, because roles belong to the whole server.
    """
    db.execute(text(SCRIPT.read_text()))
    db.execute(text("SET ROLE n8n_rag"))
    yield db
    db.execute(text("RESET ROLE"))


def refused(db, sql):
    with pytest.raises(ProgrammingError, match="permission denied"):
        with db.begin_nested():
            db.execute(text(sql))


def test_the_script_can_run_twice(db):
    db.execute(text(SCRIPT.read_text()))
    db.execute(text(SCRIPT.read_text()))

    assert db.scalar(text("SELECT rolcanlogin FROM pg_roles WHERE rolname = 'n8n_rag'")) is True


def test_the_role_has_a_connection_limit_and_a_statement_timeout(db):
    db.execute(text(SCRIPT.read_text()))

    limit, settings = db.execute(
        text("SELECT rolconnlimit, rolconfig FROM pg_roles WHERE rolname = 'n8n_rag'")
    ).one()
    assert limit == 5
    assert "statement_timeout=10s" in settings


def test_n8n_can_read_recipes_and_their_tags(as_n8n):
    as_n8n.execute(
        text(
            "SELECT r.id, r.title, r.description, r.ingredients, r.cook_minutes, "
            "r.updated_at::text, t.name FROM recipes r "
            "LEFT JOIN recipe_tags rt ON rt.recipe_id = r.id LEFT JOIN tags t ON t.id = rt.tag_id "
            "WHERE r.embedding IS NULL"
        )
    ).all()


def test_n8n_can_write_the_embedding(as_n8n):
    as_n8n.execute(text("UPDATE recipes SET embedding = NULL WHERE id = -1"))


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM users",
        "SELECT * FROM favorites",
        "UPDATE recipes SET title = 'x' WHERE id = -1",
        "DELETE FROM recipes WHERE id = -1",
        "INSERT INTO tags (name) VALUES ('Snack')",
        "UPDATE tags SET name = 'x' WHERE id = -1",
    ],
    ids=["users", "favorites", "other column", "delete", "insert", "tags"],
)
def test_n8n_can_do_nothing_else(as_n8n, sql):
    refused(as_n8n, sql)
