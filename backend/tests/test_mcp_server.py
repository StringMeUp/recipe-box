"""The MCP tools as the stdio server runs them, called through the SDK's in-memory client.

The server's httpx client is swapped for one over httpx's ASGI transport, so each
tool call goes through the real routers and the rolled-back test database, without
a running server. The same tools over HTTP are tested in test_remote_mcp.py.
"""

import httpx
import pytest
from mcp import Client
from sqlalchemy import func, select

from app import mcp_server
from app.main import app
from app.models import Recipe, User
from tests.test_recipes import PASSWORD, create, login_as, recipe_body

MCP_EMAIL = "mcp@example.com"


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def api(client, monkeypatch):
    """Points the MCP server at the test app, logged in as a registered MCP user."""
    in_process = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")
    monkeypatch.setattr(mcp_server, "_http", lambda: in_process)
    client.post("/api/auth/register", json={"email": MCP_EMAIL, "password": PASSWORD})
    monkeypatch.setenv("MCP_EMAIL", MCP_EMAIL)
    monkeypatch.setenv("MCP_PASSWORD", PASSWORD)
    return client


async def call(name, arguments):
    async with Client(mcp_server.mcp) as mcp_client:
        return await mcp_client.call_tool(name, arguments)


def recipe_count(db):
    return db.scalar(select(func.count()).select_from(Recipe))


@pytest.mark.anyio
async def test_lists_the_three_tools():
    async with Client(mcp_server.mcp) as mcp_client:
        tools = await mcp_client.list_tools()
    assert {tool.name for tool in tools.tools} == {"search_recipes", "get_recipe", "add_recipe"}


# --- search_recipes ---


@pytest.mark.anyio
async def test_search_by_text_returns_short_items(api):
    headers = login_as(api)
    pancakes = create(api, headers)
    create(api, headers, title="Tomato soup", ingredients="tomatoes\nwater", tags=["Starter"])

    result = await call("search_recipes", {"query": "flour"})

    assert not result.is_error
    assert result.structured_content == {
        "total": 1,
        "items": [
            {
                "id": pancakes["id"],
                "title": "Pancakes",
                "description": "Fluffy and quick",
                "cook_minutes": 20,
                "tags": ["Breakfast", "Vegetarian"],
            }
        ],
    }


@pytest.mark.anyio
async def test_search_by_tag(api):
    headers = login_as(api)
    create(api, headers)
    create(api, headers, title="Tomato soup", tags=["Starter"])

    result = await call("search_recipes", {"tag": "Starter"})

    assert [item["title"] for item in result.structured_content["items"]] == ["Tomato soup"]


@pytest.mark.anyio
async def test_search_limit_caps_items_but_not_total(api):
    headers = login_as(api)
    for title in ("One", "Two", "Three"):
        create(api, headers, title=title)

    result = await call("search_recipes", {"limit": 2})

    assert result.structured_content["total"] == 3
    assert [item["title"] for item in result.structured_content["items"]] == ["Three", "Two"]


@pytest.mark.anyio
async def test_search_limit_above_50_is_refused(api):
    result = await call("search_recipes", {"limit": 51})
    assert result.is_error


# --- get_recipe ---


@pytest.mark.anyio
async def test_get_recipe_returns_everything(api):
    pancakes = create(api, login_as(api))

    result = await call("get_recipe", {"recipe_id": pancakes["id"]})

    assert not result.is_error
    assert result.structured_content["ingredients"] == "200 g flour\n2 eggs\n300 ml milk"
    assert result.structured_content["steps"] == "Mix everything\nFry in a hot pan"


@pytest.mark.anyio
async def test_get_unknown_recipe_is_an_error(api):
    result = await call("get_recipe", {"recipe_id": 999999})

    assert result.is_error
    assert "No recipe with id 999999" in result.content[0].text


# --- add_recipe ---


@pytest.mark.anyio
async def test_add_recipe_is_owned_by_the_mcp_user(api, db):
    result = await call("add_recipe", recipe_body(tags=["Dessert"]))

    assert not result.is_error
    saved = result.structured_content
    assert saved["title"] == "Pancakes"
    assert saved["tags"] == ["Dessert"]
    assert saved["is_mine"] is True
    mcp_user = db.scalar(select(User).where(User.email == MCP_EMAIL))
    assert db.get(Recipe, saved["id"]).owner_id == mcp_user.id


@pytest.mark.anyio
async def test_add_without_settings_is_an_error(api, db, monkeypatch):
    monkeypatch.setenv("MCP_EMAIL", "")

    result = await call("add_recipe", recipe_body())

    assert result.is_error
    assert "MCP_EMAIL" in result.content[0].text
    assert recipe_count(db) == 0


@pytest.mark.anyio
async def test_add_with_wrong_password_is_an_error(api, db, monkeypatch):
    monkeypatch.setenv("MCP_PASSWORD", "not the password")

    result = await call("add_recipe", recipe_body())

    assert result.is_error
    assert recipe_count(db) == 0


@pytest.mark.anyio
async def test_add_with_a_bad_field_reports_the_field(api, db):
    result = await call("add_recipe", recipe_body(image_url="ftp://example.com/x.jpg"))

    assert result.is_error
    assert "image_url" in result.content[0].text
    assert recipe_count(db) == 0


@pytest.mark.anyio
async def test_add_with_an_unknown_tag_is_an_error(api, db):
    result = await call("add_recipe", recipe_body(tags=["Snack"]))

    assert result.is_error
    assert "Snack" in result.content[0].text
    assert recipe_count(db) == 0


# --- API down ---


@pytest.mark.anyio
async def test_api_down_is_an_error(monkeypatch):
    # Port 1 on this machine: nothing listens there, so the connection is refused.
    monkeypatch.setattr(mcp_server, "_http", lambda: httpx.AsyncClient(base_url="http://127.0.0.1:1"))

    result = await call("search_recipes", {})

    assert result.is_error
    assert "can't be reached" in result.content[0].text
