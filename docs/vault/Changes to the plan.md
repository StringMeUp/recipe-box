# Changes to the plan

Every change to dates or architecture since the first roadmap, oldest first.

## Dates
- **23 Dec:** the first plan had 20 steps, done by Sat 2 January. Now 34 steps (10.5 and the old 10.6 were merged, then a new 10.6 was added); the hard limit is the course deadline, Sun 10 January.
- **23–25 Dec:** most steps were finished days before their planned day: Phases 1–7 by 24 Dec, Phase 8 on 25 Dec (planned 31 Dec). The roadmap keeps the planned days.
- **25 Dec:** 10.1 and 10.2 were done before Phase 9, so the site went live with the new design.
- **25 Dec:** the steps left (9.1–9.6, 10.3–10.6) got no fixed day; they're done in order.
- **26 Dec:** 10.3 was done before 9.6.
- **26 Dec:** the roadmap said "32 small steps" and the README "27 steps"; the real count is 34. The README's table still had Phase 9–10 on 1–2 Jan with Sun 3 Jan in reserve (all fixed in 10.4).

## Steps added or moved
- **23 Dec:** 1.6 Review fixes added; Tests in CI became 1.7.
- **24 Dec:** Automation (Phase 5) moved before the core frontend (Phase 6). See [[Automation before the frontend]].
- **24 Dec:** 6.2 Playwright UI check inserted; Recipe forms became 6.3.
- **24 Dec:** one commit per step. See [[One commit per step]].
- **25 Dec:** a small fix outside the roadmap (PR #30): an unfavorited recipe leaves "My favorites" at once, which changed a 6.3 decision.
- **26 Dec:** 9.4 Rate limits added; Deploy from CI became 9.5, Remote MCP 9.6.
- **26 Dec:** 10.3 added for a bug the live UI check found; the old 10.3–10.5 became 10.4–10.6.
- **26 Dec:** 10.5 (README, docs and demo) and 10.6 (final requirements check) merged into one step, 10.5, because little was left. Both are Phase 10, and the course only forbids merging phases. Now 33 steps.
- **26 Dec:** the recorded backup of the demo was dropped: the course doesn't ask for one. The demo script stays.
- **26 Dec:** 10.6 added after 10.5: every secret and the database credential were rotated out of precaution (a scan by Claude read `.env` and the Terraform state by mistake), and Terraform was brought in line with it. Now 34 steps.

## Architecture
- **25 Dec:** "Ask" re-planned as hybrid RAG run by n8n, with Claude in n8n's AI Agent node instead of the `anthropic` SDK in the backend. See [[RAG run by n8n]].
- **25 Dec:** embeddings come from an open-source model inside the backend. See [[Embedding model in the backend]].
- **25 Dec:** n8n moved from Render to n8n Cloud; the MCP server also became remote; an Obsidian MCP added. See [[Render plus n8n Cloud]].
- **26 Dec:** the database is open to n8n Cloud's address ranges. See [[Database open to n8n Cloud]].
- **26 Dec:** 9.1 said the Obsidian MCP was "not a vault of project docs". In 10.4 the user chose a vault of project notes in `docs/vault`. See [[Obsidian notes with MCPVault]].

[[Home]]
