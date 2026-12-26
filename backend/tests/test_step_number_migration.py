"""Migration 0005 (10.3): number-only step lines leave imported recipes, not users' ones.

These tests commit real rows and move the test database down to 0004 and back
up, so they use their own connection and delete their rows at the end.
"""

import importlib.util
from pathlib import Path

import pytest
from alembic import command
from sqlalchemy import create_engine, text

from app.schemas.recipe import STEP_NUMBER_LINE
from tests.conftest import _test_database_url, alembic_config

_MIGRATION_FILE = Path(__file__).resolve().parents[1] / "alembic" / "versions" / "0005_drop_step_number_lines.py"
_spec = importlib.util.spec_from_file_location("migration_0005", _MIGRATION_FILE)
migration_0005 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(migration_0005)

LINES = ["1", "2.", "3)", "step 4", "STEP 5:", " 6 ", "1 Heat the oil.", "Step 3 Stir.", "Bake 20 minutes.", "Serve"]


@pytest.fixture
def engine(migrated_db):
    engine = create_engine(_test_database_url())
    yield engine
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM recipes WHERE title LIKE 'migration-0005 %'"))
        conn.execute(text("DELETE FROM users WHERE email = 'migration-0005@example.com'"))
    command.upgrade(alembic_config(), "head")
    engine.dispose()


def test_the_sql_rule_matches_the_python_rule(engine):
    with engine.connect() as conn:
        for line in LINES:
            in_sql = conn.scalar(text("SELECT :line ~* :rule"), {"line": line, "rule": migration_0005.STEP_NUMBER_LINE})
            assert in_sql == bool(STEP_NUMBER_LINE.fullmatch(line)), line


def test_the_migration_cleans_imported_recipes_only(engine):
    config = alembic_config()
    command.downgrade(config, "0004")
    numbered = "step 1\nHeat the oil.\n2\nAdd the onion.\n3.\n1 Stir well."
    with engine.begin() as conn:
        user_id = conn.scalar(
            text("INSERT INTO users (email, password_hash) VALUES ('migration-0005@example.com', 'x') RETURNING id")
        )
        insert = text(
            "INSERT INTO recipes (title, owner_id, external_id, ingredients, steps) "
            "VALUES (:title, :owner, :external, 'Water', :steps)"
        )
        conn.execute(insert, {"title": "migration-0005 imported", "owner": None, "external": "m5-1", "steps": numbered})
        conn.execute(insert, {"title": "migration-0005 only numbers", "owner": None, "external": "m5-2", "steps": "1\n2"})
        conn.execute(insert, {"title": "migration-0005 user", "owner": user_id, "external": None, "steps": numbered})

    command.upgrade(config, "0005")

    with engine.connect() as conn:
        steps = dict(conn.execute(text("SELECT title, steps FROM recipes WHERE title LIKE 'migration-0005 %'")).all())
    assert steps["migration-0005 imported"] == "Heat the oil.\nAdd the onion.\n1 Stir well."
    assert steps["migration-0005 only numbers"] == "1\n2"  # nothing would be left, so it stays
    assert steps["migration-0005 user"] == numbered
