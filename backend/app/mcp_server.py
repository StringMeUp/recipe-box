"""MCP server: lets an AI assistant such as Claude Code search, read and add recipes.

Two ways to reach the same three tools:
- stdio (step 7.1): `python -m app.mcp_server` from backend/. The assistant starts
  it, no port is opened, and the tools call the API at API_URL.
- HTTP (step 9.6): the API itself serves them at /mcp (see app.main). There the
  tools call the API in process, through httpx's ASGI transport.

Each tool is a thin call to the Recipe Box API with httpx, like a Retrofit
interface in front of the same endpoints the React app uses: the backend keeps
every rule.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any

import httpx
from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class McpSettings(BaseSettings):
    """Read from ../.env like the backend's settings; real environment variables win.

    Kept apart from app.config.Settings, which requires DATABASE_URL and
    JWT_SECRET: this server never touches the database.
    """

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent.parent.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    mcp_email: str = ""
    mcp_password: str = ""
    api_url: str = "http://localhost:8000"


_client: httpx.AsyncClient | None = None


def _http() -> httpx.AsyncClient:
    """One client for the server's lifetime (created on first use). Tests replace it.

    On stdio it calls the API at API_URL; once use_app() has run, the API in process.
    """
    global _client
    if _client is None:
        _client = httpx.AsyncClient(base_url=McpSettings().api_url, timeout=10)
    return _client


def use_app(app: Any) -> None:
    """Makes the tools call this ASGI app directly, with no network in between.

    Called by app.main for the HTTP server: a tool call then runs through the same
    routers, validation and rules as a browser's request. The host name is only a
    placeholder that httpx needs; nothing is looked up.
    """
    global _client
    _client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://api")


def _error_message(response: httpx.Response) -> str:
    """The API's {"detail": ...} as one readable line."""
    try:
        detail = response.json()["detail"]
    except (ValueError, KeyError, TypeError):
        return f"The API answered {response.status_code}"
    if isinstance(detail, list):  # Pydantic's field errors from a 422
        # loc is like ["body", "title"]; the last part names the field.
        return "; ".join(f"{error['loc'][-1]}: {error['msg']}" for error in detail)
    return str(detail)


async def _call(method: str, path: str, **kwargs: Any) -> Any:
    """Sends one request and returns its JSON, or raises ToolError for the assistant to read."""
    try:
        response = await _http().request(method, path, **kwargs)
    except httpx.TransportError as error:
        raise ToolError(f"The Recipe Box API can't be reached: {error}") from None
    if response.is_error:
        raise ToolError(_error_message(response))
    return response.json()


async def _login_headers(ctx: Context) -> dict[str, str]:
    """The header that sends the token for a write.

    Over HTTP: the caller's own `Authorization: Bearer <token>` header, passed on
    as it came. The tool doesn't trust it; the API checks it like any request's.
    On stdio (no headers): a fresh login as MCP_EMAIL on each write, so no token
    is kept and its 24-hour expiry never breaks a long session.
    """
    headers = ctx.headers
    if headers is not None:
        authorization = headers.get("authorization", "")
        if not authorization.removeprefix("Bearer").strip():
            raise ToolError("Log in: send Authorization: Bearer <token>")
        return {"Authorization": authorization}
    settings = McpSettings()
    if not settings.mcp_email or not settings.mcp_password:
        raise ToolError("Set MCP_EMAIL and MCP_PASSWORD in .env to add recipes")
    token = (
        await _call(
            "POST",
        "/api/auth/login",
            json={"email": settings.mcp_email, "password": settings.mcp_password},
        )
    )["access_token"]
    return {"Authorization": f"Bearer {token}"}


mcp = MCPServer("Recipe Box")


@mcp.tool()
async def search_recipes(
    query: str = "",
    tag: str | None = None,
    limit: Annotated[int, Field(ge=1, le=50)] = 10,
) -> dict[str, Any]:
    """Search recipes, newest first.

    query: words to find in title, description and ingredients; empty lists all.
    tag: one of Breakfast, Main, Starter, Dessert, Vegetarian.
    Returns the total number of matches and short items; use get_recipe for one recipe's
    ingredients and steps.
    """
    params: dict[str, Any] = {"limit": limit}
    if query:
        params["q"] = query
    if tag:
        params["tag"] = tag
    page = await _call("GET", "/api/recipes", params=params)
    fields = ("id", "title", "description", "cook_minutes", "tags")
    return {
        "total": page["total"],
        "items": [{name: recipe[name] for name in fields} for recipe in page["items"]],
    }


@mcp.tool()
async def get_recipe(recipe_id: int) -> dict[str, Any]:
    """Get one recipe with everything in it, including ingredients and steps (one per line)."""
    try:
        return await _call("GET", f"/api/recipes/{recipe_id}")
    except ToolError as error:
        if str(error) == "Recipe not found":
            raise ToolError(f"No recipe with id {recipe_id}") from None
        raise


@mcp.tool()
async def add_recipe(
    ctx: Context,
    title: str,
    ingredients: str,
    steps: str,
    description: str | None = None,
    cook_minutes: int | None = None,
    servings: int | None = None,
    image_url: str | None = None,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Add a recipe, owned by the logged-in user (over HTTP the Bearer token, on stdio MCP_EMAIL).

    ingredients and steps: one item per line. title: 1-200 characters.
    description: at most 500 characters. cook_minutes: 1-1440. servings: 1-50.
    image_url: an http or https address. tags: at most 3 of Breakfast, Main, Starter,
    Dessert, Vegetarian. Returns the saved recipe with its id.
    """
    body = {
        "title": title,
        "description": description,
        "ingredients": ingredients,
        "steps": steps,
        "cook_minutes": cook_minutes,
        "servings": servings,
        "image_url": image_url,
        "tags": tags or [],
    }
    return await _call("POST", "/api/recipes", json=body, headers=await _login_headers(ctx))


# --- HTTP (step 9.6) ---

# The SDK refuses a request whose Host isn't listed (DNS-rebinding protection).
# No Origin is allowed: assistants send none, and browsers aren't meant to call /mcp.
ALLOWED_HOSTS = ["localhost", "localhost:*", "127.0.0.1:*", "recipe-box-api-ahnr.onrender.com"]

_session_manager: StreamableHTTPSessionManager | None = None


@asynccontextmanager
async def http_session() -> AsyncIterator[None]:
    """Runs the SDK's session manager while the API runs (entered in app.main's lifespan).

    Stateless with JSON answers: each request stands alone, so nothing is lost when
    the free Render service sleeps. A manager can start only once, and the tests start
    the API many times, so each start builds a new one.
    """
    global _session_manager
    mcp.streamable_http_app(
        stateless_http=True,
        json_response=True,
        transport_security=TransportSecuritySettings(allowed_hosts=ALLOWED_HOSTS),
    )
    _session_manager = mcp.session_manager
    async with _session_manager.run():
        yield


class _HttpEndpoint:
    """The ASGI app behind /mcp: hands each request to the running session manager.

    A class instance, not a function, so Starlette passes it the raw ASGI call.
    """

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        if _session_manager is None:
            raise RuntimeError("Enter http_session() before serving /mcp")
        await _session_manager.handle_request(scope, receive, send)


http_endpoint = _HttpEndpoint()


if __name__ == "__main__":
    mcp.run()  # stdio by default
