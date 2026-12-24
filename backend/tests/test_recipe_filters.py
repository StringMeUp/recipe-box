from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import insert, select

from app.models import Recipe, User, favorites
from tests.test_recipes import ana, ben, create, imported_recipe  # noqa: F401


def titles(client, params=None, headers=None):
    response = client.get("/api/recipes", params=params or {}, headers=headers or {})
    assert response.status_code == 200, response.text
    return sorted(item["title"] for item in response.json()["items"])


def favorite(db, email, recipe_id):
    user_id = db.scalars(select(User.id).where(User.email == email)).one()
    db.execute(insert(favorites).values(user_id=user_id, recipe_id=recipe_id))


# --- tag ---


def test_tag_keeps_only_recipes_with_that_tag(client, ana):
    create(client, ana, title="Pancakes", tags=["Breakfast", "Vegetarian"])
    create(client, ana, title="Goulash", tags=["Main"])
    create(client, ana, title="Untagged", tags=[])

    assert titles(client, {"tag": "Breakfast"}) == ["Pancakes"]
    assert titles(client, {"tag": "Vegetarian"}) == ["Pancakes"]
    assert titles(client, {"tag": "Main"}) == ["Goulash"]


@pytest.mark.parametrize("tag", ["main", "Soup"])
def test_unknown_tag_gives_422(client, tag):
    response = client.get("/api/recipes", params={"tag": tag})

    assert response.status_code == 422
    assert tag in response.json()["detail"]


def test_empty_tag_and_blank_q_are_ignored(client, ana):
    create(client, ana, title="Pancakes")
    create(client, ana, title="Goulash", tags=["Main"])

    assert titles(client, {"tag": "", "q": "   "}) == ["Goulash", "Pancakes"]


# --- q ---


@pytest.mark.parametrize(
    "q", ["pancakes", "fluffy", "flour"], ids=["title", "description", "ingredients"]
)
def test_q_searches_title_description_and_ingredients(client, ana, q):
    create(client, ana, title="Pancakes", description="Fluffy and quick",
           ingredients="200 g flour\n2 eggs")
    create(client, ana, title="Goulash", description="Slow beef stew",
           ingredients="beef\nonions")

    assert titles(client, {"q": q}) == ["Pancakes"]


def test_q_matches_other_forms_of_a_word(client, ana):
    create(client, ana, title="Omelette", ingredients="1 egg")
    create(client, ana, title="Goulash", ingredients="beef")

    assert titles(client, {"q": "eggs"}) == ["Omelette"]


def test_q_without_a_match_gives_an_empty_list(client, ana):
    create(client, ana, title="Pancakes")

    response = client.get("/api/recipes", params={"q": "sushi"})

    assert response.json() == {"items": [], "total": 0}


def test_q_needs_every_word(client, ana):
    create(client, ana, title="Pancakes", ingredients="flour\neggs")
    create(client, ana, title="Omelette", ingredients="eggs\ncheese")

    assert titles(client, {"q": "eggs flour"}) == ["Pancakes"]


# --- mine and favorites ---


@pytest.mark.parametrize("param", ["mine", "favorites"])
def test_mine_and_favorites_need_a_login(client, param):
    response = client.get("/api/recipes", params={param: "true"})

    assert response.status_code == 401


def test_mine_shows_only_the_users_own_recipes(client, db, ana, ben):
    create(client, ana, title="Ana's")
    create(client, ben, title="Ben's")
    imported_recipe(db)

    assert titles(client, {"mine": "true"}, ana) == ["Ana's"]
    assert titles(client, {"mine": "true"}, ben) == ["Ben's"]
    assert titles(client, {"mine": "false"}, ana) == ["Ana's", "Ben's", "Teriyaki Chicken"]


def test_favorites_shows_only_the_users_favorites(client, db, ana, ben):
    anas = create(client, ana, title="Ana's")
    bens = create(client, ben, title="Ben's")
    imported = imported_recipe(db)
    favorite(db, "ana@example.com", bens["id"])
    favorite(db, "ana@example.com", imported.id)
    favorite(db, "ben@example.com", anas["id"])

    assert titles(client, {"favorites": "true"}, ana) == ["Ben's", "Teriyaki Chicken"]
    assert titles(client, {"favorites": "true"}, ben) == ["Ana's"]


# --- combined filters and total ---


def test_filters_combine_and_total_counts_all_matches(client, db, ana, ben):
    for number in range(3):
        create(client, ana, title=f"Ana's breakfast {number}", tags=["Breakfast"])
    create(client, ana, title="Ana's main", tags=["Main"])
    create(client, ben, title="Ben's breakfast", tags=["Breakfast"])

    response = client.get(
        "/api/recipes", params={"tag": "Breakfast", "mine": "true", "limit": 2}, headers=ana
    )

    body = response.json()
    assert len(body["items"]) == 2
    assert all(item["title"].startswith("Ana's breakfast") for item in body["items"])
    assert body["total"] == 3


# --- paging ---


def dated_recipes(client, db, headers, count):
    """Recipes "Recipe 0" (newest) to "Recipe n-1" (oldest), one day apart."""
    now = datetime.now(UTC)
    for number in range(count):
        recipe = create(client, headers, title=f"Recipe {number}")
        db.get(Recipe, recipe["id"]).created_at = now - timedelta(days=number)
    db.commit()


def page(client, **params):
    body = client.get("/api/recipes", params=params).json()
    return [item["title"] for item in body["items"]], body["total"]


def test_limit_and_offset_page_through_newest_first(client, db, ana):
    dated_recipes(client, db, ana, 5)

    assert page(client, limit=2) == (["Recipe 0", "Recipe 1"], 5)
    assert page(client, limit=2, offset=2) == (["Recipe 2", "Recipe 3"], 5)
    assert page(client, limit=2, offset=4) == (["Recipe 4"], 5)
    assert page(client, limit=2, offset=10) == ([], 5)


def test_limit_defaults_to_20(client, db, ana):
    dated_recipes(client, db, ana, 21)

    items, total = page(client)

    assert len(items) == 20
    assert total == 21


@pytest.mark.parametrize(
    "params", [{"limit": 0}, {"limit": 51}, {"offset": -1}, {"offset": 2**31}]
)
def test_limit_and_offset_out_of_range_give_422(client, params):
    assert client.get("/api/recipes", params=params).status_code == 422


def test_limit_50_is_allowed(client):
    assert client.get("/api/recipes", params={"limit": 50}).status_code == 200
