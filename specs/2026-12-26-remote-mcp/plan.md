# Step 9.6: Remote MCP server: plan

The step has one commit for everything below.

1. **Async tools**
   - `app/mcp_server.py`: `_http()` returns an `httpx.AsyncClient`; `_call` and the three tools become `async`; a `use_app(app)` sets the in-process client; `add_recipe` takes the SDK's `Context` and forwards `Authorization` when the request has headers, otherwise logs in with `MCP_EMAIL`.
   - `tests/test_mcp_server.py` moved to the async client.
2. **Mount at `/mcp`**
   - `app/main.py`: lifespan with `mcp.session_manager.run()`, mount of `streamable_http_app(stateless_http=True, json_response=True)` with the allowed hosts, `use_app(app)`.
   - `tests/test_remote_mcp.py`: the HTTP cases from `requirements.md`.
3. **Config and docs**
   - `.mcp.json` `recipe-box-live`; README, `tech-stack.md`, roadmap; tick 10.3's post-merge box.
4. **Checks and commit**
   - `validation.md`, `/ui-check` locally.
   - Commit: "Serve the MCP tools over HTTP at /mcp"
