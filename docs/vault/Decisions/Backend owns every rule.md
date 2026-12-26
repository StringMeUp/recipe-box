# Backend owns every rule

**Decision:** validation, owner checks and duplicate checks live only in the FastAPI backend. The React app, the MCP server and n8n's import all go through the API.
**Why:** one place for rules means a rule can't be skipped by using a different client. Example: 10.3 cleans step numbers in the import endpoint, not in n8n.

[[4.1 Recipes CRUD API]] · [[5.1 Daily recipe import]] · [[7.1 MCP server]] · [[10.3 Step numbers in imported recipes]] · [[Home]]
