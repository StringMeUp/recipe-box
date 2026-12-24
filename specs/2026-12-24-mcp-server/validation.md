# Step 7.1: MCP server: validation

Run with `docker compose up -d --wait`, `.venv` active in `backend/`, and the backend running for the live checks.

```bash
git diff --name-only main...HEAD
pytest -v
```

- [x] The diff lists only `specs/`, `README.md`, `.env.example`, `.mcp.json`, `backend/requirements.txt`, `backend/app/mcp_server.py` and `backend/tests/`
- [x] `pytest` passes, the new MCP tests included (170 tests, 13 of them MCP)
- [x] Each of these makes a test fail when broken on purpose (then put back): search ignoring `tag`, `add_recipe` sending no token, a `422` returned as success
- [x] Over stdio against the running backend, a test user's `search_recipes`, `get_recipe` and `add_recipe` work, and the new recipe shows in `GET /api/recipes?mine=true` for that user
- [x] From Claude Code (`claude -p` with this folder's `.mcp.json`), a question that needs `search_recipes` gets an answer built from the tool's result
- [x] `npm test` and `npm run build` in `frontend/` still pass
- [x] `/ui-check` runs clean at desktop and phone width: every page, login and logout, no console errors and no unexpected `4xx` or `5xx`
- [x] The test user and its recipes are deleted afterward

The stdio check ran the same command as `.mcp.json` from the project folder, with a throwaway `mcp-check-…@example.com` user passed as environment variables, so `.env` wasn't read or changed. Claude Code's check used `claude -p` with a temporary config holding only `recipe-box` and that user, and answered "Layered mango custard, id 45", the one dessert the API lists. `/ui-check` used `ui-check-1798150569@example.com`; its only non-2xx requests were the expected `404`s on `/recipes/999999`. Both users were deleted afterward. Inside Claude Code the server needs one approval of the project's `recipe-box` server (`/mcp`) and `MCP_EMAIL` and `MCP_PASSWORD` in `.env`, which the user sets.
