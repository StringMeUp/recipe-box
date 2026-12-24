"""MCP server: lets an AI assistant such as Claude Code search, read and add recipes.

Start it from backend/ with `python -m app.mcp_server`. It talks MCP over
stdin/stdout, so the assistant starts it and no port is opened. Each tool is a
thin call to the Recipe Box API with httpx, like a Retrofit interface in front
of the same endpoints the React app uses: the backend keeps every rule.
"""

from functools import cache
from pathlib import Path
from typing import Annotated, Any

import httpx
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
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


@cache
def _http() -> httpx.Client:
    """One client for the server's lifetime (created on first use). Tests replace it."""
    return httpx.Client(base_url=McpSettings().api_url, timeout=10)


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


def _call(method: str, path: str, **kwargs: Any) -> Any:
    """Sends one request and returns its JSON, or raises ToolError for the assistant to read."""
    try:
        response = _http().request(method, path, **kwargs)
    except httpx.TransportError as error:
        raise ToolError(f"The Recipe Box API can't be reached: {error}") from None
    if response.is_error:
        raise ToolError(_error_message(response))
    return response.json()


def _login_headers() -> dict[str, str]:
    """Logs in as MCP_EMAIL and returns the header that sends the token.

    A fresh login on each write, so no token is kept and its 24-hour expiry
    never breaks a long session.
    """
    settings = McpSettings()
    if not settings.mcp_email or not settings.mcp_password:
        raise ToolError("Set MCP_EMAIL and MCP_PASSWORD in .env to add recipes")
    token = _call(
        "POST",
        "/api/auth/login",
        json={"email": settings.mcp_email, "password": settings.mcp_password},
    )["access_token"]
    return {"Authorization": f"Bearer {token}"}


mcp = MCPServer("Recipe Box")


@mcp.tool()
def search_recipes(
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
    page = _call("GET", "/api/recipes", params=params)
    fields = ("id", "title", "description", "cook_minutes", "tags")
    return {
        "total": page["total"],
        "items": [{name: recipe[name] for name in fields} for recipe in page["items"]],
    }


@mcp.tool()
def get_recipe(recipe_id: int) -> dict[str, Any]:
    """Get one recipe with everything in it, including ingredients and steps (one per line)."""
    try:
        return _call("GET", f"/api/recipes/{recipe_id}")
    except ToolError as error:
        if str(error) == "Recipe not found":
            raise ToolError(f"No recipe with id {recipe_id}") from None
        raise


@mcp.tool()
def add_recipe(
    title: str,
    ingredients: str,
    steps: str,
    description: str | None = None,
    cook_minutes: int | None = None,
    servings: int | None = None,
    image_url: str | None = None,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Add a recipe, owned by the MCP user (MCP_EMAIL).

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
    return _call("POST", "/api/recipes", json=body, headers=_login_headers())


if __name__ == "__main__":
    mcp.run()  # stdio by default
