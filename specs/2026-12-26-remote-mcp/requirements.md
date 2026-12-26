# Step 9.6: Remote MCP server: requirements

## Context
Since 7.1 the MCP server runs only on the Mac (`python -m app.mcp_server`, stdio), so an assistant needs the repository and a local API. 9.6 lets an assistant use the **live** app: the API serves the same three tools (`search_recipes`, `get_recipe`, `add_recipe`) over streamable HTTP at `/mcp`. `tech-stack.md` left open how the remote server knows the user; you decided on 26 Dec (below). It's the last step of Phase 9.

## Scope in
- **One set of tools.** `app/mcp_server.py` keeps its three tools and stays a thin client of the API. The stdio server works as before.
- **Served by the API.** `app/main.py` mounts the server's streamable HTTP app at `/mcp`, stateless and with JSON answers (no sessions to lose when the free service sleeps or restarts). FastAPI's lifespan starts the SDK's session manager. No new Render service, no Terraform change.
- **How the remote tools reach the API.** In process: the tools become `async` and use an `httpx.AsyncClient` with `httpx.ASGITransport(app=app)`, so a remote tool call goes through the same routers, validation and rules as a browser, with no network hop and no port setting. The stdio server keeps an `AsyncClient` with `base_url=API_URL`.
- **Who adds a recipe (your choice).** The remote client sends `Authorization: Bearer <token>`, the same login token the site uses (from `POST /api/auth/login`, valid 24 h). `add_recipe` passes that header on to `POST /api/recipes`, so the API checks it as it checks every request: a missing, wrong or expired token gives the tool error "Log in: send Authorization: Bearer <token>" or the API's own `401` detail. On stdio (no HTTP headers) it logs in with `MCP_EMAIL` as before. Search and get need no token.
- **Allowed hosts.** The SDK's DNS-rebinding check stays on, with `localhost`, `127.0.0.1` and the live API's host (`recipe-box-api-ahnr.onrender.com`) allowed.
- **`.mcp.json` (your choice):** a `recipe-box-live` entry, `type: http`, `https://recipe-box-api-ahnr.onrender.com/mcp`, header `Authorization: Bearer ${RECIPE_BOX_TOKEN:-}` from your shell. Without the variable, search and get still work.
- **Tests,** through the SDK's HTTP client against the mounted app (`streamable_http_client` with an `httpx.AsyncClient` over `ASGITransport`, so no server is started):
  - `/mcp` lists the three tools
  - search and get work without a token
  - `add_recipe` with a valid token saves the recipe owned by that user
  - `add_recipe` without a token and with a wrong token gives a tool error and saves nothing
  - a request with a foreign `Host` is refused
  - the existing stdio tests, moved to the async client, still pass
- **Docs:** README (how to get a token, `export RECIPE_BOX_TOKEN=…`, the `.mcp.json` entry, the live check); `tech-stack.md` (the decision replaces "decided in 9.6"); roadmap 9.6 ✅ and Phase 9 ✅.

## Scope out
- OAuth or long-lived API tokens (you chose the login token)
- Rate limits on `/mcp` (only login, register and Ask are limited, 9.4)
- New tools or changes to the tools' arguments and answers

## Decisions
- **You chose:** the login token as a bearer header, and an entry in `.mcp.json`.
- **In-process calls** instead of the API calling its own public URL: no extra network trip through Render's proxy, and nothing to configure. In Kotlin terms: the same Retrofit interface, given an in-memory engine instead of OkHttp.
- **Async tools:** the SDK runs sync tools in a thread; async ones run on the event loop, which `ASGITransport` needs.
- **The SDK warns** that a header is "never an identity assertion". The tool doesn't trust it: it only forwards it, and the API verifies the token.

## Secrets you set
None. `RECIPE_BOX_TOKEN` is a 24-hour login token in your shell, never in a file.

## Leftover
- 9.3's open box (the 27 Dec 06:00 import on n8n Cloud) stays open; it can't be checked before then.
- 10.3's post-merge box: checked on 26 Dec, live Shakshouka has 8 steps. Ticked in this step's commit.
