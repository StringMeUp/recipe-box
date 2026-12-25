# Step 9.1: Preparation and re-plan: plan

The step has one commit for everything below.

1. **Secret scan**
   - `docker run --rm -v "$PWD":/repo zricethezav/gitleaks git /repo` (history) and `… dir /repo` with ignored files left out (working tree).
   - Read `n8n/*.json` and `.mcp.json` for keys, passwords or connection strings.
   - Findings, if any: listed in the hand-over with rotation steps; the re-plan waits until the user has rotated them.

2. **`specs/tech-stack.md`**
   - Stack lines: n8n on n8n Cloud; MCP over stdio and streamable HTTP; Obsidian MCP for Claude Code; OpenRouter not used.
   - "On Render (step 9.2)" replaced by "On n8n Cloud (step 9.3)": no `$env`, fixed backend URL, Header Auth credentials, `n8n_rag` over the database's external URL with SSL, import and publish steps, the daily schedule.
   - "Deployment": n8n removed from Terraform; the "Secrets you set" rule; the environment variable list updated.

3. **`specs/roadmap.md` and `mission.md`**
   - Phases 9 and 10 as in `requirements.md`, without fixed days (about three days from 25 Dec, deadline Sun 10 January), and "If time runs short" updated.
   - `mission.md` read; changed only where it contradicts the plan.

4. **Checks and commit**
   - Run `validation.md`, tick what passes; ✅ on 9.1 in the roadmap.
   - Commit: "Re-plan deployment for Render and n8n Cloud"
