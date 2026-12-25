from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import insert, select

from app.models import Recipe, User, favorites
from tests.test_auth import token_for

PASSWORD = "correct horse"


def recipe_body(**changes):
    body = {
        "title": "Pancakes",
        "description": "Fluffy and quick",
        "ingredients": "200 g flour\n2 eggs\n300 ml milk",
        "steps": "Mix everything\nFry in a hot pan",
        "cook_minutes": 20,
        "servings": 4,
        "image_url": "https://example.com/pancakes.jpg",
        "tags": ["Breakfast", "Vegetarian"],
    }
    return body | changes


def login_as(client, email="ana@example.com"):
    """Registers a user and returns the headers that log them in."""
    client.post("/api/auth/register", json={"email": email, "password": PASSWORD})
    response = client.post("/api/auth/login", json={"email": email, "password": PASSWORD})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def ana(client):
    return login_as(client, "ana@example.com")


@pytest.fixture
def ben(client):
    return login_as(client, "ben@example.com")


def create(client, headers, **changes):
    response = client.post("/api/recipes", json=recipe_body(**changes), headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def imported_recipe(db):
    recipe = Recipe(
        external_id="52772", title="Teriyaki Chicken", ingredients="chicken", steps="cook"
    )
    db.add(recipe)
    db.commit()
    return recipe


# --- create ---


def test_create_returns_the_recipe_owned_by_the_user(client, db, ana):
    body = create(client, ana)

    user = db.scalars(select(User)).one()
    expected = recipe_body()
    for field in ["title", "description", "ingredients", "steps", "cook_minutes",
                  "servings", "image_url", "tags"]:
        assert body[field] == expected[field]
    assert body["owner_id"] == user.id
    assert body["is_mine"] is True
    assert body["is_favorite"] is False
    assert db.get(Recipe, body["id"]).owner_id == user.id


def test_create_trims_text_and_saves_blank_optional_fields_as_null(client, ana):
    body = create(
        client, ana, title="  Pancakes  ", ingredients=" flour \n", description="   ",
        image_url="", tags=["Main", "Main"],
    )

    assert body["title"] == "Pancakes"
    assert body["ingredients"] == "flour"
    assert body["description"] is None
    assert body["image_url"] is None
    assert body["tags"] == ["Main"]


def test_create_accepts_only_the_required_fields(client, ana):
    response = client.post(
        "/api/recipes",
        json={"title": "Toast", "ingredients": "bread", "steps": "toast it"},
        headers=ana,
    )

    assert response.status_code == 201
    body = response.json()
    assert body["tags"] == []
    assert body["cook_minutes"] is None


def test_create_without_login_gives_401(client):
    assert client.post("/api/recipes", json=recipe_body()).status_code == 401


@pytest.mark.parametrize(
    "changes",
    [
        {"title": "   "},
        {"title": "x" * 201},
        {"description": "x" * 501},
        {"ingredients": " \n "},
        {"steps": ""},
        {"cook_minutes": 0},
        {"cook_minutes": 1441},
        {"servings": 0},
        {"servings": 51},
        {"image_url": "ftp://example.com/a.jpg"},
        {"image_url": "javascript:alert(1)"},
        {"image_url": "https://"},
        {"tags": ["Main", "Dessert", "Starter", "Breakfast"]},
        {"tags": ["main"]},
        {"tags": ["Soup"]},
    ],
)
def test_create_with_invalid_input_gives_422(client, db, ana, changes):
    response = client.post("/api/recipes", json=recipe_body(**changes), headers=ana)

    assert response.status_code == 422
    assert db.scalars(select(Recipe)).all() == []


def test_unknown_tag_names_the_tag(client, ana):
    response = client.post("/api/recipes", json=recipe_body(tags=["Soup"]), headers=ana)

    assert response.json() == {"detail": "Unknown tag: Soup"}


@pytest.mark.parametrize(
    "changes",
    [
        {"title": "x" * 200, "description": "x" * 500},
        {"cook_minutes": 1, "servings": 1},
        {"cook_minutes": 1440, "servings": 50},
        {"tags": ["Main", "Dessert", "Starter"]},
        {"image_url": "http://example.com/a.jpg"},
    ],
)
def test_create_accepts_values_at_the_limits(client, ana, changes):
    assert client.post("/api/recipes", json=recipe_body(**changes), headers=ana).status_code == 201


# --- read ---


def test_get_returns_the_recipe_to_a_visitor(client, ana):
    created = create(client, ana)

    response = client.get(f"/api/recipes/{created['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Pancakes"
    assert body["is_mine"] is False
    assert body["is_favorite"] is False


def test_get_shows_is_mine_and_is_favorite_for_the_logged_in_user(client, db, ana, ben):
    created = create(client, ana)
    ben_id = db.scalars(select(User.id).where(User.email == "ben@example.com")).one()
    db.execute(insert(favorites).values(user_id=ben_id, recipe_id=created["id"]))

    as_ana = client.get(f"/api/recipes/{created['id']}", headers=ana).json()
    as_ben = client.get(f"/api/recipes/{created['id']}", headers=ben).json()

    assert (as_ana["is_mine"], as_ana["is_favorite"]) == (True, False)
    assert (as_ben["is_mine"], as_ben["is_favorite"]) == (False, True)


def test_get_returns_utc_timestamps(client, ana):
    created = create(client, ana)

    assert created["created_at"].endswith("Z") or created["created_at"].endswith("+00:00")


def test_get_a_missing_recipe_gives_404(client):
    assert client.get("/api/recipes/999999").status_code == 404


def test_get_with_an_expired_token_gives_401(client, ana, db):
    created = create(client, ana)
    user_id = db.scalars(select(User.id)).one()
    expired = token_for(user_id, expires_in=timedelta(minutes=-1))

    response = client.get(
        f"/api/recipes/{created['id']}", headers={"Authorization": f"Bearer {expired}"}
    )

    assert response.status_code == 401


# --- list ---


def test_list_is_empty_without_recipes(client):
    assert client.get("/api/recipes").json() == {"items": [], "total": 0}


def test_list_returns_newest_first_with_the_total(client, db, ana):
    older = create(client, ana, title="Older")
    newer = create(client, ana, title="Newer")
    # In a test everything runs in one transaction, where now() never moves,
    # so the ages are set by hand.
    db.get(Recipe, older["id"]).created_at = datetime.now(UTC) - timedelta(days=1)
    db.get(Recipe, newer["id"]).created_at = datetime.now(UTC)
    db.commit()

    body = client.get("/api/recipes").json()

    assert [item["title"] for item in body["items"]] == ["Newer", "Older"]
    assert body["total"] == 2


def test_list_orders_by_created_at_not_by_id(client, db, ana):
    first = create(client, ana, title="Created first, but dated later")
    create(client, ana, title="Created second")
    db.get(Recipe, first["id"]).created_at = datetime.now(UTC) + timedelta(days=1)
    db.commit()

    titles = [item["title"] for item in client.get("/api/recipes").json()["items"]]

    assert titles[0] == "Created first, but dated later"


def test_list_returns_at_most_20_but_counts_all(client, ana):
    for number in range(21):
        create(client, ana, title=f"Recipe {number}")

    body = client.get("/api/recipes").json()

    assert len(body["items"]) == 20
    assert body["total"] == 21


def test_list_shows_is_mine_and_is_favorite_per_user(client, db, ana, ben):
    anas = create(client, ana, title="Ana's")
    create(client, ben, title="Ben's")
    ana_id = db.scalars(select(User.id).where(User.email == "ana@example.com")).one()
    db.execute(insert(favorites).values(user_id=ana_id, recipe_id=anas["id"]))

    def flags(headers=None):
        items = client.get("/api/recipes", headers=headers or {}).json()["items"]
        return {item["title"]: (item["is_mine"], item["is_favorite"]) for item in items}

    assert flags() == {"Ana's": (False, False), "Ben's": (False, False)}
    assert flags(ana) == {"Ana's": (True, True), "Ben's": (False, False)}
    assert flags(ben) == {"Ana's": (False, False), "Ben's": (True, False)}


# --- update ---


def test_update_replaces_every_field(client, db, ana):
    created = create(client, ana)

    response = client.put(
        f"/api/recipes/{created['id']}",
        json={"title": "Crêpes", "ingredients": "flour", "steps": "fry", "tags": ["Dessert"]},
        headers=ana,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Crêpes"
    assert body["tags"] == ["Dessert"]
    # Left out of the body, so set to null: PUT replaces the whole recipe.
    assert body["description"] is None
    assert body["cook_minutes"] is None
    assert body["image_url"] is None
    assert db.get(Recipe, created["id"]).title == "Crêpes"


def test_update_moves_updated_at_even_when_only_the_tags_change(client, db, ana):
    created = create(client, ana)
    long_ago = datetime(2020, 1, 1, tzinfo=UTC)
    db.get(Recipe, created["id"]).updated_at = long_ago
    db.commit()

    body = client.put(
        f"/api/recipes/{created['id']}", json=recipe_body(tags=["Main"]), headers=ana
    ).json()

    assert datetime.fromisoformat(body["updated_at"]) > long_ago
    assert body["created_at"] == created["created_at"]


def test_update_without_login_gives_401(client, ana):
    created = create(client, ana)

    assert client.put(f"/api/recipes/{created['id']}", json=recipe_body()).status_code == 401


def test_update_of_someone_elses_recipe_gives_403(client, db, ana, ben):
    created = create(client, ana)

    response = client.put(
        f"/api/recipes/{created['id']}", json=recipe_body(title="Mine now"), headers=ben
    )

    assert response.status_code == 403
    assert db.get(Recipe, created["id"]).title == "Pancakes"


def test_update_of_an_imported_recipe_gives_403(client, db, ana):
    recipe = imported_recipe(db)

    response = client.put(f"/api/recipes/{recipe.id}", json=recipe_body(), headers=ana)

    assert response.status_code == 403


def test_update_of_a_missing_recipe_gives_404(client, ana):
    assert client.put("/api/recipes/999999", json=recipe_body(), headers=ana).status_code == 404


def test_update_with_invalid_input_gives_422_and_changes_nothing(client, db, ana):
    created = create(client, ana)

    response = client.put(
        f"/api/recipes/{created['id']}", json=recipe_body(tags=["Soup"]), headers=ana
    )

    assert response.status_code == 422
    db.expire_all()
    assert sorted(tag.name for tag in db.get(Recipe, created["id"]).tags) == [
        "Breakfast", "Vegetarian"
    ]


# --- delete ---


def test_delete_removes_the_recipe(client, db, ana):
    created = create(client, ana)

    response = client.delete(f"/api/recipes/{created['id']}", headers=ana)

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/api/recipes/{created['id']}").status_code == 404


def test_delete_without_login_gives_401(client, ana):
    created = create(client, ana)

    assert client.delete(f"/api/recipes/{created['id']}").status_code == 401


def test_delete_of_someone_elses_recipe_gives_403(client, db, ana, ben):
    created = create(client, ana)

    assert client.delete(f"/api/recipes/{created['id']}", headers=ben).status_code == 403
    assert db.get(Recipe, created["id"]) is not None


def test_delete_of_an_imported_recipe_gives_403(client, db, ana):
    recipe = imported_recipe(db)

    assert client.delete(f"/api/recipes/{recipe.id}", headers=ana).status_code == 403


def test_delete_of_a_missing_recipe_gives_404(client, ana):
    assert client.delete("/api/recipes/999999", headers=ana).status_code == 404


def test_an_id_too_large_for_postgres_gives_422_not_500(client):
    assert client.get("/api/recipes/99999999999").status_code == 422


# --- video and source links (10.2) ---

VIDEO = "https://www.youtube.com/watch?v=4aZr5hZXP_s"
SOURCE = "https://example.com/pancakes"


@pytest.mark.parametrize(
    "video_url",
    [
        "https://www.youtube.com/watch?v=4aZr5hZXP_s",
        "https://youtube.com/watch?v=4aZr5hZXP_s",
        "https://youtu.be/a-b_C1234xY",
    ],
)
def test_create_saves_a_youtube_video_and_a_source_link(client, db, ana, video_url):
    body = create(client, ana, video_url=video_url, source_url=SOURCE)

    assert body["video_url"] == video_url
    assert body["source_url"] == SOURCE
    stored = db.get(Recipe, body["id"])
    assert (stored.video_url, stored.source_url) == (video_url, SOURCE)


def test_create_without_links_saves_them_as_null(client, ana):
    body = create(client, ana, video_url="  ", source_url="")

    assert body["video_url"] is None
    assert body["source_url"] is None


@pytest.mark.parametrize(
    "changes",
    [
        {"video_url": "https://vimeo.com/76979871"},
        {"video_url": "https://youtube.com.evil.example/watch?v=4aZr5hZXP_s"},  # another host
        {"video_url": "http://www.youtube.com/watch?v=4aZr5hZXP_s"},  # not https
        {"video_url": "https://www.youtube.com/watch?v=4aZr5hZXP_"},  # 10 characters
        {"video_url": "https://www.youtube.com/watch?v=4aZr5hZXP_s1"},  # 12 characters
        {"video_url": "https://www.youtube.com/playlist?list=PL4aZr5hZXP_s"},
        {"video_url": "https://evil.example/?https://youtu.be/4aZr5hZXP_s"},
        {"source_url": "javascript:alert(1)"},
        {"source_url": "example.com/pancakes"},
    ],
)
def test_create_with_a_bad_link_gives_422_and_saves_nothing(client, db, ana, changes):
    response = client.post("/api/recipes", json=recipe_body(**changes), headers=ana)

    assert response.status_code == 422
    assert db.scalars(select(Recipe)).first() is None


def test_update_sets_and_clears_both_links(client, db, ana):
    recipe_id = create(client, ana)["id"]

    url = f"/api/recipes/{recipe_id}"
    response = client.put(url, json=recipe_body(video_url=VIDEO, source_url=SOURCE), headers=ana)
    assert (response.json()["video_url"], response.json()["source_url"]) == (VIDEO, SOURCE)

    # PUT replaces the whole recipe: a body without the links removes them.
    response = client.put(url, json=recipe_body(), headers=ana)
    assert response.status_code == 200
    assert (response.json()["video_url"], response.json()["source_url"]) == (None, None)
    db.expire_all()
    assert db.get(Recipe, recipe_id).video_url is None
