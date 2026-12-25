import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import select, text
from sqlalchemy.exc import DataError, IntegrityError

from app.database import Base
from app.models import Recipe, Tag, User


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


# Reflecting recipes warns that SQLAlchemy doesn't know the type "vector"; that column is skipped.
@pytest.mark.filterwarnings("ignore:Did not recognize type 'vector'")
def test_models_match_the_migrations(db):
    # Compares the tables the migrations built with the model classes.
    # Alembic doesn't compare check constraints; the tests above cover that one.
    # recipes.embedding and its index are left out: the models don't map it, because the backend
    # never reads it (8.1), and SQLAlchemy has no vector type to compare it with.
    context = MigrationContext.configure(
        db.connection(), opts={"include_object": _not_the_embedding}
    )
    assert compare_metadata(context, Base.metadata) == []


def _not_the_embedding(obj, name, type_, reflected, compare_to):
    if type_ == "column":
        return not (name == "embedding" and obj.table.name == "recipes")
    return name != "recipes_embedding_idx"


def _recipe(db) -> Recipe:
    recipe = Recipe(title="Pancakes", ingredients="2 eggs", steps="Mix.\nFry.")
    db.add(recipe)
    db.flush()
    return recipe


def test_migration_enables_pgvector(db):
    assert db.scalar(text("SELECT count(*) FROM pg_extension WHERE extname = 'vector'")) == 1


def test_embedding_is_a_nullable_vector_of_768(db):
    column = db.execute(
        text(
            "SELECT format_type(a.atttypid, a.atttypmod), NOT a.attnotnull "
            "FROM pg_attribute a WHERE a.attrelid = 'recipes'::regclass "
            "AND a.attname = 'embedding'"
        )
    ).one()
    assert column == ("vector(768)", True)

    # A recipe saved without one has none.
    recipe = _recipe(db)
    assert db.scalar(text("SELECT embedding FROM recipes WHERE id = :id"), {"id": recipe.id}) is None


def test_embedding_has_an_hnsw_cosine_index(db):
    definition = db.scalar(
        text("SELECT indexdef FROM pg_indexes WHERE indexname = 'recipes_embedding_idx'")
    )
    assert "USING hnsw (embedding vector_cosine_ops)" in definition


def test_a_vector_of_768_numbers_can_be_saved(db):
    recipe = _recipe(db)
    vector = "[" + ",".join(["0.5"] * 768) + "]"
    db.execute(
        text("UPDATE recipes SET embedding = CAST(:v AS vector) WHERE id = :id"),
        {"v": vector, "id": recipe.id},
    )

    saved = db.scalar(
        text("SELECT vector_dims(embedding) FROM recipes WHERE id = :id"), {"id": recipe.id}
    )
    assert saved == 768


def test_a_vector_of_another_length_is_refused(db):
    recipe = _recipe(db)
    with pytest.raises(DataError, match="expected 768 dimensions, not 384"):
        db.execute(
            text("UPDATE recipes SET embedding = CAST(:v AS vector) WHERE id = :id"),
            {"v": "[" + ",".join(["0.5"] * 384) + "]", "id": recipe.id},
        )
