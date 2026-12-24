import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database import Base
from app.models import Tag, User


def _violated_constraint(error: IntegrityError) -> str:
    """The name of the constraint Postgres says was broken."""
    return error.orig.diag.constraint_name


def test_lower_case_email_is_saved(db):
    db.add(User(email="ana@example.com", password_hash="hash"))
    db.flush()

    saved = db.scalars(select(User)).one()
    assert saved.id is not None
    assert saved.created_at is not None


def test_duplicate_email_is_refused(db):
    db.add(User(email="ana@example.com", password_hash="hash"))
    db.flush()

    db.add(User(email="ana@example.com", password_hash="other"))
    with pytest.raises(IntegrityError) as error:
        db.flush()
    assert _violated_constraint(error.value) == "users_email_key"


def test_email_with_capital_letters_is_refused(db):
    db.add(User(email="Ana@Example.com", password_hash="hash"))
    with pytest.raises(IntegrityError) as error:
        db.flush()
    assert _violated_constraint(error.value) == "users_email_lowercase"


def test_migration_seeds_the_five_tags(db):
    names = db.scalars(select(Tag.name).order_by(Tag.id)).all()
    assert names == ["Breakfast", "Main", "Starter", "Dessert", "Vegetarian"]


def test_models_match_the_migrations(db):
    # Compares the tables the migrations built with the model classes.
    # Alembic doesn't compare check constraints; the tests above cover that one.
    context = MigrationContext.configure(db.connection())
    assert compare_metadata(context, Base.metadata) == []
