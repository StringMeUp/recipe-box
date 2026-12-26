# Step 10.4: Obsidian MCP: requirements

## Context
`tech-stack.md` plans an Obsidian MCP server, a tool for Claude Code only, so the agent can read and write notes in an Obsidian vault. It left the server, the vault and the notes open. You decided on 26 Dec (below). Obsidian isn't installed on the Mac, and it doesn't need to be.

## Scope in
- **Server (your choice):** MCPVault (`@bitbonsai/mcpvault`), pinned to `0.20.0` and started with `npx`, like Playwright MCP. It reads and writes the vault's Markdown files directly: Obsidian doesn't need to be running, and there's no plugin and no API key. It can't touch files outside the vault, or `.obsidian`, `.git` and dotfiles. Needs Node 22.12 or later (the Mac has 26). MCPVault is a third-party server, not made by Obsidian: the vault is a plain Markdown folder that the Obsidian app opens, and Obsidian publishes no library or MCP server of its own.
- **Vault (your choice):** `docs/vault/`, committed, so the professor can read the notes on GitHub or open the folder in Obsidian ("Open folder as vault"). `.mcp.json` gets an `obsidian` entry: `npx -y @bitbonsai/mcpvault@0.20.0 docs/vault` (a relative path, so it works in any clone; the repo's own path has a space in it). `docs/vault/.obsidian/` (Obsidian's own settings) goes into `.gitignore`.
- **Notes (your choice).** Claude writes them through the MCP tools. Short and plain:
  - `Home.md`: what the vault is, with links to everything else
  - `Steps/`: one note per finished step (`1.1 Constitution.md` … `10.4 Obsidian MCP.md`), 3–5 lines each: what was built, the key decision, and links to `Home` and its decisions (`[[...]]`); `Home` groups the steps by phase
  - `Decisions/`: one note per important decision with its reasons, for example automation before the frontend, Render + n8n Cloud, Haiku for answers, the embedding model in the backend, the login token for the remote MCP, rate limits in memory
  - `Changes to the plan.md`: every change to dates or architecture since the first roadmap, one line each with date and reason (for example the 25 Dec re-plan, 10.1–10.3 done out of order, 9.4 added). The roadmap's "32 small steps" becomes 34 and the README's "27 steps" and old Phase 9–10 dates are corrected in this commit; 9.1's "not a vault of project docs" is replaced by your choice
  - `Demo script.md`: a first draft for 10.5, which finishes it
- **Sources:** the roadmap, `tech-stack.md`, the spec folders and git history. Nothing new is invented, and the notes never hold secrets.
- **Docs:** README section "Obsidian notes" (what it is, how to open the vault, how Claude Code uses it); `tech-stack.md` (the decision replaces "picked in step 10.4"); roadmap 10.4 ✅.
- **Leftover:** 9.6's two post-merge boxes, checked on 26 Dec, ticked in this commit.

## Scope out
- Code in `backend/` or `frontend/`, and so no new tests and no `/ui-check` (nothing in the app changes)
- Notes for 10.5 and 10.6: those steps add their own step note (one line added to CLAUDE.md's workflow, step 6)
- Obsidian plugins, themes or settings; syncing the vault anywhere

## Decisions
- **You chose:** MCPVault, `docs/vault` in the repo, notes for steps, decisions, the demo draft and the changes to the plan.
- **No automated test:** the step adds config and notes, no code. The check is real: a stdio smoke test of the pinned server (list tools, write, read), then Claude Code itself writing and reading a note after a restart. In Kotlin terms: we add a library dependency and use it; we don't test the library.
- **Pinned version**, as with Playwright MCP, so a new release can't change the tools under us.

## Secrets you set
None.
