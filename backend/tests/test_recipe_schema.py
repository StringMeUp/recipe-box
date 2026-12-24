from datetime import UTC, datetime

import pytest
from sqlalchemy import delete, func, insert, select
from sqlalchemy.exc import IntegrityError

from app.models import Recipe, Tag, User, favorites, recipe_tags


def _violated_constraint(error: IntegrityError) -> str:
    """The name of the constraint Postgres says was broken."""
    return error.orig.diag.constraint_name


def make_user(db, email="ana@example.com") -> User:
    user = User(email=email, password_hash="hash")
    db.add(user)
    db.flush()
    return user


def make_recipe(db, **fields) -> Recipe:
    values = {"title": "Omelette", "ingredients": "2 eggs", "steps": "Fry the eggs."}
    values.update(fields)
    recipe = Recipe(**values)
    db.add(recipe)
    db.flush()
    return recipe


def tag(db, name) -> Tag:
    return db.scalars(select(Tag).where(Tag.name == name)).one()


# --- external_id ---


def test_duplicate_external_id_is_refused(db):
    make_recipe(db, external_id="52772")
    with pytest.raises(IntegrityError) as error:
        make_recipe(db, external_id="52772")
    assert _violated_constraint(error.value) == "recipes_external_id_key"


def test_many_recipes_without_external_id_are_allowed(db):
    make_recipe(db)
    make_recipe(db)
    assert db.scalar(select(func.count()).select_from(Recipe)) == 2


# --- limits ---


@pytest.mark.parametrize(
    "field, value, constraint",
    [
        ("title", "", "recipes_title_length"),
        ("title", "x" * 201, "recipes_title_length"),
        ("description", "x" * 501, "recipes_description_length"),
        ("ingredients", "", "recipes_ingredients_not_empty"),
        ("steps", "", "recipes_steps_not_empty"),
        ("cook_minutes", 0, "recipes_cook_minutes_range"),
        ("cook_minutes", 1441, "recipes_cook_minutes_range"),
        ("servings", 0, "recipes_servings_range"),
        ("servings", 51, "recipes_servings_range"),
    ],
)
def test_value_outside_its_limit_is_refused(db, field, value, constraint):
    with pytest.raises(IntegrityError) as error:
        make_recipe(db, **{field: value})
    assert _violated_constraint(error.value) == constraint


@pytest.mark.parametrize(
    "fields",
    [
        {"title": "x"},
        {"title": "x" * 200},
        {"description": "x" * 500},
        {"cook_minutes": 1, "servings": 1},
        {"cook_minutes": 1440, "servings": 50},
        {"description": None, "cook_minutes": None, "servings": None},
    ],
)
def test_value_at_its_limit_is_saved(db, fields):
    recipe = make_recipe(db, **fields)
    assert recipe.id is not None


# --- many-to-many links ---


def test_recipe_has_many_tags_and_tag_has_many_recipes(db):
    main, vegetarian = tag(db, "Main"), tag(db, "Vegetarian")
    first = make_recipe(db, tags=[main, vegetarian])
    second = make_recipe(db, tags=[main])
    db.expire_all()

    assert sorted(t.name for t in db.get(Recipe, first.id).tags) == [
        "Main",
        "Vegetarian",
    ]
    recipes_with_main = db.scalars(
        select(recipe_tags.c.recipe_id).where(recipe_tags.c.tag_id == main.id)
    ).all()
    assert sorted(recipes_with_main) == sorted([first.id, second.id])


def test_two_users_favorite_the_same_recipe(db):
    ana = make_user(db, "ana@example.com")
    ben = make_user(db, "ben@example.com")
    recipe = make_recipe(db)
    ana.favorite_recipes.append(recipe)
    ben.favorite_recipes.append(recipe)
    db.flush()

    fans = db.scalars(
        select(favorites.c.user_id).where(favorites.c.recipe_id == recipe.id)
    ).all()
    assert sorted(fans) == sorted([ana.id, ben.id])


def test_same_favorite_twice_is_refused(db):
    ana = make_user(db)
    recipe = make_recipe(db)
    db.execute(insert(favorites).values(user_id=ana.id, recipe_id=recipe.id))
    with pytest.raises(IntegrityError) as error:
        db.execute(insert(favorites).values(user_id=ana.id, recipe_id=recipe.id))
    assert _violated_constraint(error.value) == "favorites_pkey"


# --- cascades ---
# The deletes are plain SQL, so the database's ON DELETE CASCADE does the work,
# not SQLAlchemy.


def test_deleting_a_user_deletes_their_recipes_and_favorites(db):
    ana = make_user(db, "ana@example.com")
    ben = make_user(db, "ben@example.com")
    anas_recipe = make_recipe(db, owner=ana)
    imported = make_recipe(db, external_id="52772")
    ana.favorite_recipes.append(imported)
    ben.favorite_recipes.append(imported)
    db.flush()
    ana_id, anas_recipe_id, imported_id = ana.id, anas_recipe.id, imported.id

    db.execute(delete(User).where(User.id == ana_id))

    remaining = db.scalars(select(Recipe.id)).all()
    assert anas_recipe_id not in remaining
    assert imported_id in remaining
    fans = db.scalars(
        select(favorites.c.user_id).where(favorites.c.recipe_id == imported_id)
    ).all()
    assert fans == [ben.id]


def test_deleting_a_recipe_deletes_its_tag_links_and_favorites(db):
    ana = make_user(db)
    recipe = make_recipe(db, tags=[tag(db, "Main"), tag(db, "Vegetarian")])
    ana.favorite_recipes.append(recipe)
    db.flush()
    recipe_id = recipe.id

    db.execute(delete(Recipe).where(Recipe.id == recipe_id))

    links = db.scalar(
        select(func.count())
        .select_from(recipe_tags)
        .where(recipe_tags.c.recipe_id == recipe_id)
    )
    favorite_rows = db.scalar(
        select(func.count())
        .select_from(favorites)
        .where(favorites.c.recipe_id == recipe_id)
    )
    assert links == 0
    assert favorite_rows == 0
    assert db.scalar(select(func.count()).select_from(Tag)) == 5


def test_deleting_a_tag_in_use_is_refused(db):
    main = tag(db, "Main")
    make_recipe(db, tags=[main])
    with pytest.raises(IntegrityError) as error:
        db.execute(delete(Tag).where(Tag.id == main.id))
    assert _violated_constraint(error.value) == "recipe_tags_tag_id_fkey"


# --- full-text search ---


def test_search_stems_words_and_ranks_title_above_ingredients(db):
    in_title = make_recipe(db, title="Egg fried rice", ingredients="rice\nsoy sauce")
    in_ingredients = make_recipe(db, title="Pancakes", ingredients="2 eggs\nflour")
    unrelated = make_recipe(db, title="Tomato soup", ingredients="tomatoes")

    query = func.websearch_to_tsquery("english", "egg")
    rank = func.ts_rank(Recipe.search_vector, query)
    rows = db.execute(
        select(Recipe.id, rank).where(
            Recipe.search_vector.op("@@")(query),
            Recipe.id.in_([in_title.id, in_ingredients.id, unrelated.id]),
        )
    ).all()
    ranks = dict(rows)

    # "eggs" in the ingredients is found by "egg"; the soup isn't found.
    assert set(ranks) == {in_title.id, in_ingredients.id}
    assert ranks[in_title.id] > ranks[in_ingredients.id]


# --- updated_at ---


def test_updating_a_recipe_changes_updated_at(db):
    # now() is fixed inside one transaction, so start from an old time.
    long_ago = datetime(2020, 1, 1, tzinfo=UTC)
    recipe = make_recipe(db, updated_at=long_ago)

    recipe.title = "Better omelette"
    db.flush()
    db.refresh(recipe)

    assert recipe.updated_at > long_ago
