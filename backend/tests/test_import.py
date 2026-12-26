import pytest
from sqlalchemy import func, select

from app.config import get_settings
from app.models import Recipe
from tests.test_recipes import login_as, recipe_body

URL = "/api/recipes/import"


def key_header():
    return {"X-API-Key": get_settings().ingest_api_key}


def import_body(**changes):
    """What n8n sends for one TheMealDB meal."""
    body = {
        "external_id": "52772",
        "title": "Teriyaki Chicken Casserole",
        "ingredients": "3/4 cup soy sauce\n2 chicken breasts",
        "steps": "Preheat oven to 350F.\nBake for 35 minutes.",
        "image_url": "https://www.themealdb.com/images/media/meals/wvpsxx1468256321.jpg",
        "tags": ["Main"],
    }
    return body | changes


def rows_with(db, external_id):
    return db.scalar(
        select(func.count()).select_from(Recipe).where(Recipe.external_id == external_id)
    )


def test_a_new_meal_is_saved_without_an_owner(client, db):
    # A user exists and even sends their token: the recipe still belongs to no one.
    headers = key_header() | login_as(client)
    response = client.post(URL, json=import_body(), headers=headers)

    assert response.status_code == 201
    recipe = response.json()
    assert recipe["created"] is True
    assert recipe["title"] == "Teriyaki Chicken Casserole"
    assert recipe["owner_id"] is None
    assert recipe["is_mine"] is False
    stored = db.get(Recipe, recipe["id"])
    assert stored.external_id == "52772"
    assert stored.owner_id is None


def test_the_given_tags_are_saved(client, db):
    response = client.post(URL, json=import_body(tags=["Dessert", "Vegetarian"]), headers=key_header())

    assert response.status_code == 201
    assert response.json()["tags"] == ["Dessert", "Vegetarian"]
    assert sorted(t.name for t in db.get(Recipe, response.json()["id"]).tags) == [
        "Dessert",
        "Vegetarian",
    ]


def test_a_duplicate_is_not_saved_again_and_keeps_the_first_version(client, db):
    first = client.post(URL, json=import_body(), headers=key_header())
    second = client.post(
        URL, json=import_body(title="Changed title", tags=["Dessert"]), headers=key_header()
    )

    assert second.status_code == 200
    assert second.json()["created"] is False
    assert second.json()["id"] == first.json()["id"]
    assert second.json()["title"] == "Teriyaki Chicken Casserole"
    assert second.json()["tags"] == ["Main"]
    assert rows_with(db, "52772") == 1


def test_an_imported_recipe_appears_in_the_list(client):
    client.post(URL, json=import_body(), headers=key_header())

    items = client.get("/api/recipes").json()["items"]

    assert [item["title"] for item in items] == ["Teriyaki Chicken Casserole"]


def test_an_unknown_tag_gives_422_and_saves_nothing(client, db):
    response = client.post(URL, json=import_body(tags=["Seafood"]), headers=key_header())

    assert response.status_code == 422
    assert "Seafood" in response.json()["detail"]
    assert rows_with(db, "52772") == 0


@pytest.mark.parametrize(
    "changes",
    [
        {"external_id": ""},
        {"external_id": "x" * 51},
        {"title": "x" * 201},
        {"ingredients": "  "},
        {"steps": ""},
        {"image_url": "ftp://example.com/a.jpg"},
        {"source_url": "ftp://example.com/recipe"},
        {"tags": ["Main", "Dessert", "Starter", "Breakfast"]},
    ],
)
def test_a_body_that_breaks_a_rule_gives_422(client, db, changes):
    response = client.post(URL, json=import_body(**changes), headers=key_header())

    assert response.status_code == 422
    assert db.scalar(select(func.count()).select_from(Recipe)) == 0


@pytest.mark.parametrize(
    "headers",
    [{}, {"X-API-Key": "wrong-key"}, {"X-API-Key": ""}],
    ids=["missing", "wrong", "empty"],
)
def test_without_the_right_key_gives_401_and_saves_nothing(client, db, headers):
    response = client.post(URL, json=import_body(), headers=headers)

    assert response.status_code == 401
    assert response.json() == {"detail": "Missing or wrong API key"}
    assert rows_with(db, "52772") == 0


def test_a_login_token_is_not_the_ingest_key(client, db):
    response = client.post(URL, json=import_body(), headers=login_as(client))

    assert response.status_code == 401


def test_the_video_and_source_links_are_saved(client, db):
    video = "https://www.youtube.com/watch?v=4aZr5hZXP_s"
    source = "https://www.allrecipes.com/recipe/teriyaki-chicken-casserole"
    response = client.post(
        URL, json=import_body(video_url=video, source_url=source), headers=key_header()
    )

    assert response.status_code == 201
    assert (response.json()["video_url"], response.json()["source_url"]) == (video, source)
    stored = db.get(Recipe, response.json()["id"])
    assert (stored.video_url, stored.source_url) == (video, source)


@pytest.mark.parametrize(
    "video_url", ["https://vimeo.com/76979871", "not a link", "https://youtu.be/short"]
)
def test_a_strange_video_link_is_saved_as_null_and_the_recipe_still_saved(
    client, db, video_url
):
    response = client.post(URL, json=import_body(video_url=video_url), headers=key_header())

    assert response.status_code == 201
    assert response.json()["video_url"] is None
    assert db.get(Recipe, response.json()["id"]).video_url is None


# --- step-number lines (10.3) -------------------------------------------------------


def test_lines_that_are_only_a_step_number_are_dropped(client, db):
    steps = "step 1\nHeat the oil.\nSTEP 2:\nAdd the onion.\n3.\nStir.\n4)\nServe.\n5"
    response = client.post(URL, json=import_body(steps=steps), headers=key_header())

    assert response.status_code == 201
    assert response.json()["steps"] == "Heat the oil.\nAdd the onion.\nStir.\nServe."


def test_a_number_followed_by_text_stays(client, db):
    steps = "1 Heat the oil.\n2. Add 2 onions.\nStep 3 Stir for 10 minutes."
    response = client.post(URL, json=import_body(steps=steps), headers=key_header())

    assert response.json()["steps"] == steps


def test_steps_made_only_of_numbers_give_422_and_save_nothing(client, db):
    response = client.post(URL, json=import_body(steps="1\n2\nstep 3"), headers=key_header())

    assert response.status_code == 422
    assert rows_with(db, "52772") == 0


def test_a_users_recipe_keeps_its_number_lines(client):
    headers = login_as(client)
    response = client.post("/api/recipes", json=recipe_body(steps="1\nMix.\n2\nBake."), headers=headers)

    assert response.json()["steps"] == "1\nMix.\n2\nBake."
