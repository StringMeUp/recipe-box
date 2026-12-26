# Demo script

About 10 minutes, shown live.

**Before you start:** open https://recipe-box-api-ahnr.onrender.com/api/health and the live site about two minutes early, so the free services are awake. Have these tabs open: the live site, the API's `/docs`, n8n Cloud, the GitHub repository (Pull requests, Actions), and Claude Code in the repository with `RECIPE_BOX_TOKEN` exported (README "Remote MCP server"). Use a fresh e-mail such as `demo-<date>@example.com`.

1. **What it is (30 s).** The GitHub repository. *"Recipe Box is a shared recipe collection. I built it in 10 phases, 33 small steps, with spec-driven development: each step has a spec folder in `specs/`, one branch and one pull request."* Open `specs/` and one spec folder (requirements, plan, validation).
2. **Browse (1 min).** The live site. Click the tag chip *Dessert*, then type `chicken` in the search: the list updates as you type. Clear it with ✕ and scroll to *Load more*. Open a recipe with a ▶ Video badge: the video plays in the page, with the ingredients beside the steps and *View original recipe*. *"Imported recipes come from TheMealDB through n8n."*
3. **Account and my recipes (2 min).** *Register* with the demo e-mail. *New recipe*: click Save on an empty form to show the errors under each field. Then fill it in: `Garlic toast`, ingredients `bread` / `garlic` / `butter`, steps `Toast` / `Rub with garlic` / `Butter`, 10 min, tag Breakfast. Save, then *Edit* (change it to 12 min) and Save. Click the heart and open *My favorites*. Back on the recipe, *Delete* → *Yes, delete*. On an imported recipe there is no Edit. *"The backend checks this too: someone else's recipe gives 403."*
4. **Ask (1 min).** *Ask* → click *What can I cook with eggs in 20 minutes?* *"The backend sends the question to an n8n agent. Claude Haiku searches with one fixed SQL query that mixes vector search (meaning) and full-text search (words), and answers only from those recipes."* Click a `[1]` link. Mention that when n8n is down the page still shows the keyword results.
5. **n8n Cloud (1 min).** The three workflows: *Import recipes* (daily at 06:00, plus a webhook), *Embed recipes* (after each save, and hourly) and *Ask agent*. Open the executions list. *"The exports are committed in `n8n/`. n8n uses the database only as the `n8n_rag` role, with fixed, parameterized queries."*
6. **Backend and database (1 min).** The live `/docs`: the endpoints and *Authorize*. In the repository, `backend/alembic/versions/` (five migrations) and the README's Data model: five tables, one-to-many (users → recipes) and many-to-many (recipe tags, favorites).
7. **MCP (1 min).** In Claude Code: *"Search the live Recipe Box for a chicken recipe"*, then *"Add a recipe called Demo lemonade to the live Recipe Box: lemons, sugar, water; squeeze, stir, chill"*. Reload *My recipes* on the site, logged in as the token's user: it's there. *"Three tools, one of them a write, served by the API at `/mcp`."*
8. **Tests and CI/CD (1 min).** A merged pull request's green checks (backend, frontend, scripts). Actions → the latest run on `main` → the `deploy` job: Render deploy hooks, waiting until live, then the health check. `infra/` holds the Terraform that created the Render services. *"No secret is in git. Terraform keeps them in its local state, which is ignored."*
9. **Obsidian notes (30 s).** `docs/vault/Home.md` on GitHub: one note per step, decisions and changes to the plan, written by Claude Code through an Obsidian MCP server.
10. **Close (15 s).** *"The README's 'For the professor' table links every part."*

[[Home]]
