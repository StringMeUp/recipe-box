# Step 9.6: Remote MCP server: validation

```bash
cd backend && pytest && cd ../frontend && npm test
# local API running; tools/list over HTTP:
curl -s localhost:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

Before the commit:
- [x] Backend and frontend tests pass (303 and 83). Breaking the header forwarding on purpose (always log in as `MCP_EMAIL`) made 3 remote tests fail
- [x] Locally, `curl` to `/mcp` lists the three tools, searches, refuses `add_recipe` without a token, adds one with a real login token (deleted afterwards), and answers `421` to a foreign `Host`; the stdio server, started through the SDK's stdio client, still searches. The README's token command was run against the local API
- [x] `/ui-check` locally (API on 8001 and a second Vite on 5174, because the API already on 8000 runs without `--reload`): home, tag, search, Load more, recipe page, not found, register, login, My recipes, My favorites, New recipe, Ask, phone menu, log out; only the expected `404` on `/recipes/999999`
- [x] 10.3's post-merge box ticked
- [x] Roadmap: 9.6 ✅, Phase 9 ✅

After you merge (CI deploys):
- [x] From Claude Code, `recipe-box-live` searches and reads a live recipe without a token (26 Dec: "egg" → 11 results, recipe 25)
- [x] With `RECIPE_BOX_TOKEN` set, it adds a recipe that shows on the live site; you delete it there afterwards (26 Dec: recipe 26 "MCP test toast", `is_mine` true)
