# Step 7.1: MCP server: requirements

## Context
The API can list, read and write recipes since Phase 4. This step lets an AI assistant such as Claude Code use it too: a small MCP server, run on the Mac over stdio, offers three tools and turns each call into a normal API request with `httpx`. The assistant is the client; the app calls no AI here (that's Phase 8). The backend doesn't change.

## Scope in
- **`backend/app/mcp_server.py`**, started with `python -m app.mcp_server` from `backend/`, built with `MCPServer` from the `mcp` SDK:
  - `search_recipes(query="", tag=None, limit=10)`: `GET /api/recipes?q=&tag=&limit=`. Returns `{total, items}`, each item `{id, title, description, cook_minutes, tags}`. `limit` 1–50.
  - `get_recipe(recipe_id)`: `GET /api/recipes/{id}`. Returns the whole recipe; a `404` is an error "No recipe with id N".
  - `add_recipe(title, ingredients, steps, description=None, cook_minutes=None, servings=None, image_url=None, tags=[])`: logs in with `MCP_EMAIL` and `MCP_PASSWORD` (`POST /api/auth/login`), then `POST /api/recipes`. Returns the new recipe. `ingredients` and `steps` are text with one item per line, as in the API.
  - Errors come back as tool errors the assistant can read: missing `MCP_EMAIL` or `MCP_PASSWORD`, a wrong login, a `422` with each field's message, an API that can't be reached, any other error status.
- **Settings:** `MCP_EMAIL`, `MCP_PASSWORD` and `API_URL` (default `http://localhost:8000`), read from `../.env` like the backend's, real environment variables winning.
- **`.mcp.json`:** a `recipe-box` server next to `playwright`, so Claude Code in this folder can start it.
- **`requirements.txt`:** `mcp` 2.4.1 and what it pulls in.
- **Tests** (`tests/test_mcp_server.py`) through the SDK's in-memory `Client`, with the API served by the test app on the rolled-back test database:
  - the three tools are listed
  - search by text and by tag, and `limit`
  - get a recipe; an unknown id is an error
  - add a recipe: it's owned by the MCP user and its tags are saved
  - add without settings, with a wrong password, and with a bad field are errors and save nothing
  - the API down is an error
- **README:** how to create the MCP user, fill `.env`, and use the tools from Claude Code.

## Scope out
- Editing, deleting or favoriting from MCP (the roadmap asks for three tools)
- Deploying the MCP server (`tech-stack.md`: it runs on the Mac only)
- Any backend or API change

## Decisions
- The user said to finish this step in one go, so the spec isn't stopped for review; the open points below were decided without asking and are named in the hand-over.
- The tools call the API over HTTP instead of the backend's services directly, so the website's login and ownership rules apply to them unchanged. The trade-off is that the backend must be running for the tools to work.
- Reading is open in the API, so `search_recipes` and `get_recipe` don't log in. `add_recipe` logs in on each call: no token is kept, so a 24-hour expiry can't break a long session. One extra request per added recipe is fine.
- `search_recipes` returns short items, not whole recipes, so a search doesn't fill the assistant's context; `get_recipe` gives the rest.
- The tools take the same field shapes as the API (text with one item per line, tag names), so the server stays as thin as a router and the backend's rules and messages apply unchanged.
- The MCP settings are a small `pydantic-settings` class inside `mcp_server.py`, not in `config.py`: the backend's `Settings` requires `DATABASE_URL` and `JWT_SECRET`, which the MCP server doesn't need.
- Tests replace the server's `httpx.Client` with FastAPI's `TestClient` (which is an `httpx.Client`), so every tool call goes through the real routers and database rules without a running server or network.
- `.mcp.json` starts it as `backend/.venv/bin/python -m app.mcp_server` with `PYTHONPATH=backend`, so it works from the project folder once `backend/.venv` exists.
- `.mcp.json` also lists `n8n-mcp`, the local n8n's own MCP server (`http://localhost:5678/mcp-server/http`), added by the user so Claude Code can reach n8n's workflows; it isn't part of `mcp_server.py` and has no tests here.
- The spec folder uses today's date (24 Dec), the day it was written.
