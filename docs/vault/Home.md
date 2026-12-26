# Recipe Box notes

Project notes for Recipe Box, the IT 502 course project. Claude Code writes them through the Obsidian MCP server (step 10.4). Open this folder in Obsidian with "Open folder as vault". The source of truth stays in `specs/`; these notes are the short version.

- [[Changes to the plan]]
- [[Demo script]]

## Steps
- **Phase 1, Constitution and skeleton:** [[1.1 Constitution]] · [[1.2 Local services]] · [[1.3 Backend skeleton]] · [[1.4 Frontend skeleton]] · [[1.5 PR draft command]] · [[1.6 Review fixes]] · [[1.7 Tests in CI]]
- **Phase 2, Database schema:** [[2.1 Users and tags]] · [[2.2 Recipes, recipe tags and favorites]]
- **Phase 3, Authentication:** [[3.1 Login API]] · [[3.2 Login pages]]
- **Phase 4, Core backend:** [[4.1 Recipes CRUD API]] · [[4.2 List, filters and favorites API]]
- **Phase 5, Automation:** [[5.1 Daily recipe import]]
- **Phase 6, Core frontend:** [[6.1 Recipe list and recipe page]] · [[6.2 Playwright MCP UI check]] · [[6.3 Recipe forms and favorites]]
- **Phase 7, MCP server:** [[7.1 MCP server]]
- **Phase 8, RAG:** [[8.1 Embedding endpoint and pgvector]] · [[8.2 Embed recipes workflow]] · [[8.3 Ask agent workflow]] · [[8.4 Ask API and page]]
- **Phase 9, Deployment and CI/CD:** [[9.1 Preparation and re-plan]] · [[9.2 First deployment on Render]] · [[9.3 Workflows on n8n Cloud]] · [[9.4 Rate limits]] · [[9.5 Deploy from CI]] · [[9.6 Remote MCP server]]
- **Phase 10, Final polish:** [[10.1 Redesign and search fixes]] · [[10.2 Recipe videos]] · [[10.3 Step numbers in imported recipes]] · [[10.4 Obsidian MCP]] · [[10.5 README, demo and final check]] · [[10.6 Terraform after the key rotation]]

## Decisions
[[Recipe Box as the topic]] · [[Plain-text ingredients and steps]] · [[Automation before the frontend]] · [[Backend owns every rule]] · [[One commit per step]] · [[UI check before every hand-over]] · [[RAG run by n8n]] · [[Embedding model in the backend]] · [[Haiku for answers]] · [[Render plus n8n Cloud]] · [[Database open to n8n Cloud]] · [[Rate limits in memory]] · [[Deploy from CI with deploy hooks]] · [[Login token for the remote MCP]] · [[Obsidian notes with MCPVault]] · [[Secrets in tfvars after the rotation]]
