# Step 9.1: Preparation and re-plan: requirements

## Context
The deployment plan changed on 25 Dec. The API, the static site and Postgres go to Render, created by Terraform as before. n8n doesn't: it runs on **n8n Cloud** (14-day trial, which covers the submission on Sun 10 January; the user pays for a month before the exam if needed), with our three workflows imported and published there. The recipe-box MCP server becomes reachable over the internet, an Obsidian MCP is added for Claude Code, and the final README tells the professor how to reach the frontend, the API, the database and n8n.

`specs/tech-stack.md` and `specs/roadmap.md` still describe n8n on Render (Terraform, schema `n8n`, 512 MB tuning, a GitHub Actions schedule that wakes it) and a stdio-only MCP server. This step checks that nothing secret has leaked so far and rewrites those parts, before any deployment work starts.

## Scope in
- **Secret scan:** gitleaks over the whole git history and the working tree (`.env` and other ignored files excluded), and a look at `n8n/*.json` and `.mcp.json`. Result reported in the hand-over. If anything is found: what, where, and the steps for the user to rotate it. Claude doesn't print secret values.
- **`specs/roadmap.md`:** Phases 9 and 10 rewritten:
  - **9.1 Preparation and re-plan** (this step)
  - **9.2 First deployment on Render:** `infra/main.tf` for Postgres, the API and the static site; `vector` and role creation checked first; the user runs `terraform apply`; the live page reaches the live API
  - **9.3 Workflows on n8n Cloud:** the workflows changed so they don't use `$env`; the `n8n_rag` role on the Render database; credentials created by the user; the three workflows imported and published; the API's `N8N_URL` set; "Ask" answers with sources on the live site; `n8n-mcp` in `.mcp.json` points at the cloud instance
  - **9.4 Deploy from CI:** on a merge to `main`, tests, the Render deploy hooks, a wait until live, a `/api/health` check
  - **9.5 Remote MCP server:** the same three tools over streamable HTTP, mounted in the API, live on Render
  - 10.1, 10.2 ✅ unchanged
  - **10.3 Obsidian MCP** for Claude Code
  - **10.4 README, docs and demo:** the professor's guide to all four parts, local run, tests, demo script and recorded backup
  - **10.5 Final requirements check** against the course's "Requirements and Grading"
  - No fixed day per step: the remaining steps are done in order, in about three days from the re-plan (25 Dec); Sun 10 January stays the course deadline. The roadmap's intro and "If time runs short" are updated to match
- **`specs/tech-stack.md`:** the n8n Cloud section replaces "On Render (step 9.2)"; the "Deployment" section without n8n; the MCP section with the HTTP transport; Obsidian MCP named as a Claude Code tool; the environment variable list updated; OpenRouter named as not used.
- **`specs/mission.md`:** only if a sentence there contradicts the new plan.
- **Secrets rule for later steps:** each deployment step's spec has a "Secrets you set" table (name, where it goes, how to make it). Written into `tech-stack.md`.

## Scope out
- Any code, workflow, Terraform or CI change (9.2–9.5)
- Deciding the details each later step decides in its own spec: MCP authentication (9.5), the Obsidian MCP server and vault (10.3), how the professor gets database and n8n access (10.4)

## Decisions
- **The user chose:** open-ended dates for the remaining steps, finished in about three days; Render for everything but n8n, Terraform kept; n8n Cloud trial; the recipe-box MCP made remote; an Obsidian MCP for Claude Code (not a vault of project docs); OpenRouter not used, since the RAG already uses Claude (n8n credential) and the backend's own Nomic embeddings.
- **Why the workflows must change (9.3):** n8n Cloud doesn't let nodes read `$env`. Today they read `BACKEND_URL`, `INGEST_API_KEY` and the three webhook secrets from it. The backend URL becomes a fixed value in each workflow (it isn't secret); the key and the secrets move into n8n credentials (Header Auth), which also keeps them out of the exported files.
- **No GitHub Actions schedule for the import:** n8n Cloud doesn't sleep, so its own daily schedule runs. The free Render API does sleep; n8n's calls wake it, and the import's retry rules are checked in 9.3.
- **The remote MCP lives inside the API service** (mounted at a path such as `/mcp`), not as a fourth Render service: free services sleep and cost a slot, and the tools already call the API.
- **gitleaks runs from its Docker image** (`zricethezav/gitleaks`), since it isn't installed on the Mac and Docker already is. Nothing is added to the project for it.
- **Quick scan before this spec** (grep over all 122 commits): no `.env`, `*.tfvars`, state or key file was ever committed, and no Anthropic, OpenRouter, AWS, GitHub-token, JWT or Render-password pattern appears in any added line. gitleaks confirms it properly.
