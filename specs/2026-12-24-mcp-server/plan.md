# Step 7.1: MCP server: plan

The step has one commit for everything below.

1. **MCP server with tests**
   - `requirements.txt`: `mcp==2.4.1` and its dependencies.
   - `backend/app/mcp_server.py`: settings, the `httpx` client, the three tools and their errors.
   - `backend/tests/test_mcp_server.py`: the cases in `requirements.md`.
   - Check that the important tests can fail: search ignoring `tag`, `add_recipe` without the login token, a `422` reported as success.

2. **Claude Code, docs and checks**
   - `.mcp.json`: the `recipe-box` server.
   - README: the MCP section; `.env.example` comment for the three variables.
   - Run `validation.md`, including a real call from Claude Code; tick what passes; ✅ on 7.1 and Phase 7 in the roadmap.
   - Commit: "Add the MCP server"
