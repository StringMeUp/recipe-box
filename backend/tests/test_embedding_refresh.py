"""After a recipe is saved, its old vector is cleared and n8n is asked for a new one (8.2)."""

import logging

import httpx
import pytest
from sqlalchemy import text

from app.config import get_settings
from app.main import app
from app.services.n8n import N8nClient, get_n8n
from tests.test_import import URL as IMPORT_URL
from tests.test_import import import_body, key_header
from tests.test_recipes import login_as, recipe_body

VECTOR = "[" + ",".join(["0.5"] * 768) + "]"


def create(client, headers, **changes):
    return client.post("/api/recipes", json=recipe_body(**changes), headers=headers).json()


def store_vector(db, recipe_id):
    db.execute(
        text("UPDATE recipes SET embedding = CAST(:v AS vector) WHERE id = :id"),
        {"v": VECTOR, "id": recipe_id},
    )


def embedding_and_updated_at(db, recipe_id):
    return db.execute(
        text("SELECT embedding, updated_at FROM recipes WHERE id = :id"), {"id": recipe_id}
    ).one()


# --- When the backend asks n8n -------------------------------------------------


def test_creating_a_recipe_starts_the_embedding(client, fake_n8n):
    response = client.post("/api/recipes", json=recipe_body(), headers=login_as(client))

    assert response.status_code == 201
    assert fake_n8n.embedding_starts == 1


def test_editing_a_recipe_starts_the_embedding(client, fake_n8n):
    ana = login_as(client)
    recipe = create(client, ana)

    response = client.put(f"/api/recipes/{recipe['id']}", json=recipe_body(title="Crêpes"), headers=ana)

    assert response.status_code == 200
    assert fake_n8n.embedding_starts == 2


def test_a_new_import_starts_the_embedding_and_a_duplicate_does_not(client, fake_n8n):
    assert client.post(IMPORT_URL, json=import_body(), headers=key_header()).status_code == 201
    assert fake_n8n.embedding_starts == 1

    assert client.post(IMPORT_URL, json=import_body(), headers=key_header()).status_code == 200
    assert fake_n8n.embedding_starts == 1


def test_delete_and_favorite_do_not_start_the_embedding(client, fake_n8n):
    ana = login_as(client)
    recipe = create(client, ana)
    fake_n8n.embedding_starts = 0

    client.put(f"/api/recipes/{recipe['id']}/favorite", json={"is_favorite": True}, headers=ana)
    client.delete(f"/api/recipes/{recipe['id']}", headers=ana)

    assert fake_n8n.embedding_starts == 0


def test_refused_requests_do_not_start_the_embedding(client, fake_n8n):
    ana = login_as(client)
    recipe = create(client, ana)
    bob = login_as(client, "bob@example.com")
    fake_n8n.embedding_starts = 0

    assert client.post("/api/recipes", json=recipe_body()).status_code == 401
    assert client.post("/api/recipes", json=recipe_body(title=""), headers=ana).status_code == 422
    assert client.put(f"/api/recipes/{recipe['id']}", json=recipe_body(), headers=bob).status_code == 403
    assert client.put("/api/recipes/999999", json=recipe_body(), headers=ana).status_code == 404
    assert client.post(IMPORT_URL, json=import_body(), headers={"X-API-Key": "wrong"}).status_code == 401

    assert fake_n8n.embedding_starts == 0


# --- The stored vector ----------------------------------------------------------


def test_editing_clears_the_stored_vector(client, db):
    ana = login_as(client)
    recipe = create(client, ana)
    store_vector(db, recipe["id"])
    assert embedding_and_updated_at(db, recipe["id"]).embedding is not None

    client.put(f"/api/recipes/{recipe['id']}", json=recipe_body(title="Crêpes"), headers=ana)

    assert embedding_and_updated_at(db, recipe["id"]).embedding is None


def test_changing_only_the_tags_clears_the_vector_and_moves_updated_at(client, db):
    # n8n saves a vector only if updated_at is still what it read, so a
    # tags-only edit must move updated_at too.
    ana = login_as(client)
    recipe = create(client, ana)
    store_vector(db, recipe["id"])
    # Each test runs in one transaction, where now() never changes: move the
    # stored time back so the edit's now() is later.
    db.execute(
        text("UPDATE recipes SET updated_at = updated_at - interval '1 minute' WHERE id = :id"),
        {"id": recipe["id"]},
    )
    before = embedding_and_updated_at(db, recipe["id"]).updated_at

    client.put(f"/api/recipes/{recipe['id']}", json=recipe_body(tags=["Dessert"]), headers=ana)

    after = embedding_and_updated_at(db, recipe["id"])
    assert after.embedding is None
    assert after.updated_at > before


def test_a_new_recipe_has_no_vector(client, db):
    recipe = create(client, login_as(client))

    assert embedding_and_updated_at(db, recipe["id"]).embedding is None


# --- The real client, with a fake transport: nothing leaves the machine ----------


@pytest.fixture
def n8n_settings(monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "n8n_url", "http://n8n.test:5678/")
    monkeypatch.setattr(settings, "embed_webhook_secret", "test-embed-secret")
    return settings


def client_answering(handler):
    requests = []

    def record(request):
        requests.append(request)
        return handler(request)

    return N8nClient(httpx.Client(transport=httpx.MockTransport(record))), requests


def test_the_client_calls_the_webhook_with_the_secret(n8n_settings):
    n8n, requests = client_answering(lambda request: httpx.Response(202, json={"started": True}))

    n8n.start_embedding()

    assert len(requests) == 1
    request = requests[0]
    assert request.method == "POST"
    assert str(request.url) == "http://n8n.test:5678/webhook/embed-recipes"
    assert request.headers["X-Webhook-Secret"] == "test-embed-secret"
    assert request.extensions["timeout"]["read"] == 5


def test_the_client_does_nothing_without_an_n8n_url(n8n_settings, monkeypatch):
    monkeypatch.setattr(n8n_settings, "n8n_url", "")
    n8n, requests = client_answering(lambda request: httpx.Response(202))

    n8n.start_embedding()

    assert requests == []


@pytest.mark.parametrize(
    "answer",
    [
        lambda request: (_ for _ in ()).throw(httpx.ConnectError("refused", request=request)),
        lambda request: httpx.Response(500),
        lambda request: httpx.Response(403),
    ],
    ids=["n8n down", "n8n error", "wrong secret"],
)
def test_a_failing_n8n_is_logged_not_raised(n8n_settings, caplog, answer):
    n8n, _ = client_answering(answer)

    with caplog.at_level(logging.WARNING, logger="app.services.n8n"):
        n8n.start_embedding()

    assert "Could not start Embed recipes" in caplog.text


def test_with_n8n_down_the_recipe_is_still_saved(client, n8n_settings):
    # The real client, failing: the request still succeeds and the recipe exists.
    def down(request):
        raise httpx.ConnectError("refused", request=request)

    n8n, requests = client_answering(down)
    app.dependency_overrides[get_n8n] = lambda: n8n
    ana = login_as(client)

    response = client.post("/api/recipes", json=recipe_body(), headers=ana)

    assert response.status_code == 201
    assert len(requests) == 1
    assert client.get(f"/api/recipes/{response.json()['id']}").status_code == 200
