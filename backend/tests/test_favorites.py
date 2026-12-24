import pytest
from sqlalchemy import func, select

from app.models import favorites
from tests.test_recipes import ana, ben, create, imported_recipe  # noqa: F401


def set_favorite(client, recipe_id, is_favorite, headers):
    return client.put(
        f"/api/recipes/{recipe_id}/favorite", json={"is_favorite": is_favorite}, headers=headers
    )


def favorite_rows(db):
    return db.scalar(select(func.count()).select_from(favorites))


def test_set_favorite_returns_the_recipe_marked_as_favorite(client, db, ana, ben):
    recipe = create(client, ben)

    response = set_favorite(client, recipe["id"], True, ana)

    assert response.status_code == 200
    assert response.json()["id"] == recipe["id"]
    assert response.json()["is_favorite"] is True
    assert favorite_rows(db) == 1


def test_setting_a_favorite_twice_keeps_one_row(client, db, ana):
    recipe = create(client, ana)

    set_favorite(client, recipe["id"], True, ana)
    response = set_favorite(client, recipe["id"], True, ana)

    assert response.status_code == 200
    assert response.json()["is_favorite"] is True
    assert favorite_rows(db) == 1


def test_remove_favorite(client, db, ana):
    recipe = create(client, ana)
    set_favorite(client, recipe["id"], True, ana)

    response = set_favorite(client, recipe["id"], False, ana)

    assert response.status_code == 200
    assert response.json()["is_favorite"] is False
    assert favorite_rows(db) == 0


def test_removing_a_favorite_that_isnt_set_is_fine(client, db, ana):
    recipe = create(client, ana)

    response = set_favorite(client, recipe["id"], False, ana)

    assert response.status_code == 200
    assert response.json()["is_favorite"] is False


def test_removing_keeps_other_users_favorites(client, db, ana, ben):
    recipe = create(client, ana)
    set_favorite(client, recipe["id"], True, ana)
    set_favorite(client, recipe["id"], True, ben)

    set_favorite(client, recipe["id"], False, ana)

    assert client.get(f"/api/recipes/{recipe['id']}", headers=ben).json()["is_favorite"]
    assert favorite_rows(db) == 1


def test_an_imported_recipe_can_be_a_favorite(client, db, ana):
    recipe = imported_recipe(db)

    response = set_favorite(client, recipe.id, True, ana)

    assert response.status_code == 200
    assert response.json()["is_favorite"] is True


def test_favorite_needs_a_login(client, ana):
    recipe = create(client, ana)

    assert set_favorite(client, recipe["id"], True, {}).status_code == 401


def test_favorite_of_a_missing_recipe_gives_404(client, ana):
    assert set_favorite(client, 999999, True, ana).status_code == 404


@pytest.mark.parametrize("body", [{}, {"is_favorite": None}, {"is_favorite": "maybe"}])
def test_favorite_needs_a_boolean(client, ana, body):
    recipe = create(client, ana)

    response = client.put(f"/api/recipes/{recipe['id']}/favorite", json=body, headers=ana)

    assert response.status_code == 422


def test_favorite_shows_in_the_list_and_the_recipe_page_for_that_user_only(client, ana, ben):
    recipe = create(client, ben, title="Ben's")
    create(client, ben, title="Other")
    set_favorite(client, recipe["id"], True, ana)

    def is_favorite(headers):
        return client.get(f"/api/recipes/{recipe['id']}", headers=headers).json()["is_favorite"]

    assert is_favorite(ana) is True
    assert is_favorite(ben) is False
    assert is_favorite({}) is False
    listed = client.get("/api/recipes", params={"favorites": "true"}, headers=ana).json()
    assert [item["title"] for item in listed["items"]] == ["Ben's"]
    assert listed["items"][0]["is_favorite"] is True
    assert client.get("/api/recipes", params={"favorites": "true"}, headers=ben).json() == {
        "items": [], "total": 0
    }
