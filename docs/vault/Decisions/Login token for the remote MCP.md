# Login token for the remote MCP

**Decision (26 Dec):** the remote MCP at `/mcp` uses the normal 24-hour login token as `Authorization: Bearer`. `add_recipe` forwards it to the API; search and read need none.
**Why:** no OAuth and no long-lived keys to manage. The API checks the token like any request, so the MCP server trusts nothing itself.

[[9.6 Remote MCP server]] · [[Home]]
