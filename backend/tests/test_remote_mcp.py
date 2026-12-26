"""The MCP tools over streamable HTTP at /mcp (step 9.6).

The SDK's real HTTP client talks to the API through httpx's ASGI transport, so the
requests go through the mounted /mcp route, the session manager and, inside the
tools, the real routers and the rolled-back test database, without a running server.
"""

from contextlib import asynccontextmanager

import httpx2
import pytest
from fastapi.testclient import TestClient
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from sqlalchemy import func, select

from app import mcp_server
from app.database import get_db
from app.main import app
from app.models import Recipe, User
from tests.test_recipes import PASSWORD, create, login_as, recipe_body


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def api(db):
    """The API on the test database, for setting up users and recipes.

    Not entered with `with`, so its lifespan doesn't run here: each test starts the
    MCP session manager itself, on its own event loop, in connect().
    """
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.pop(get_db, None)


@asynccontextmanager
async def connect(headers=None, host="localhost"):
    """An MCP client connected to /mcp over HTTP, as Claude Code connects to the live API."""
    http = httpx2.AsyncClient(
        transport=httpx2.ASGITransport(app=app), base_url=f"http://{host}", headers=headers
    )
    async with mcp_server.http_session(), http:
        async with Client(streamable_http_client(f"http://{host}/mcp", http_client=http)) as mcp_client:
            yield mcp_client


def recipe_count(db):
    return db.scalar(select(func.count()).select_from(Recipe))


@pytest.mark.anyio
async def test_lists_the_three_tools(api):
    async with connect() as mcp_client:
        tools = await mcp_client.list_tools()
    assert {tool.name for tool in tools.tools} == {"search_recipes", "get_recipe", "add_recipe"}


@pytest.mark.anyio
async def test_search_and_get_need_no_token(api):
    pancakes = create(api, login_as(api))

    async with connect() as mcp_client:
        found = await mcp_client.call_tool("search_recipes", {"query": "flour"})
        recipe = await mcp_client.call_tool("get_recipe", {"recipe_id": pancakes["id"]})

    assert [item["id"] for item in found.structured_content["items"]] == [pancakes["id"]]
    assert recipe.structured_content["steps"] == "Mix everything\nFry in a hot pan"


@pytest.mark.anyio
async def test_add_with_a_token_is_owned_by_that_user(api, db, monkeypatch):
    # An MCP_EMAIL user exists too, so a tool that logged in as MCP_EMAIL would be caught.
    monkeypatch.setenv("MCP_EMAIL", "mcp@example.com")
    monkeypatch.setenv("MCP_PASSWORD", PASSWORD)
    login_as(api, email="mcp@example.com")
    headers = login_as(api, email="cook@example.com")  # the header Claude Code sends

    async with connect(headers) as mcp_client:
        result = await mcp_client.call_tool("add_recipe", recipe_body(tags=["Dessert"]))

    assert not result.is_error
    cook = db.scalar(select(User).where(User.email == "cook@example.com"))
    assert db.get(Recipe, result.structured_content["id"]).owner_id == cook.id


@pytest.mark.anyio
async def test_add_without_a_token_is_an_error(api, db):
    async with connect() as mcp_client:
        result = await mcp_client.call_tool("add_recipe", recipe_body())

    assert result.is_error
    assert "Authorization: Bearer" in result.content[0].text
    assert recipe_count(db) == 0


@pytest.mark.anyio
async def test_add_with_an_empty_bearer_is_an_error(api, db):
    # What .mcp.json sends when RECIPE_BOX_TOKEN isn't set.
    async with connect({"Authorization": "Bearer "}) as mcp_client:
        result = await mcp_client.call_tool("add_recipe", recipe_body())

    assert result.is_error
    assert "Authorization: Bearer" in result.content[0].text
    assert recipe_count(db) == 0


@pytest.mark.anyio
async def test_add_with_a_wrong_token_is_an_error(api, db):
    async with connect({"Authorization": "Bearer not-a-real-token"}) as mcp_client:
        result = await mcp_client.call_tool("add_recipe", recipe_body())

    assert result.is_error
    assert recipe_count(db) == 0


@pytest.mark.anyio
async def test_a_foreign_host_is_refused(api):
    async with mcp_server.http_session():
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=app), base_url="http://evil.example.com"
        ) as http:
            response = await http.post(
                "/mcp",
                json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                headers={"Accept": "application/json, text/event-stream"},
            )

    assert response.status_code == 421


def test_the_live_host_is_allowed():
    assert "recipe-box-api-ahnr.onrender.com" in mcp_server.ALLOWED_HOSTS
