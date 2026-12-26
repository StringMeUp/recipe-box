# Step 10.4: Obsidian MCP: plan

The step has one commit for everything below.

1. **Server and vault**
   - `.mcp.json`: `obsidian` entry, `npx -y @bitbonsai/mcpvault@0.20.0 docs/vault`
   - `docs/vault/Home.md` (a first note, so the vault exists); `.gitignore`: `docs/vault/.obsidian/`
   - Stdio smoke test from the scratchpad: initialize, list tools, write and read a note
2. **Restart:** you restart Claude Code (`claude --continue` keeps this conversation) and approve `obsidian` with `/mcp`
3. **Notes through MCP:** Steps, Decisions, Changes to the plan, Demo script; `Home.md` links them
4. **Docs:** README "Obsidian notes"; `tech-stack.md`; CLAUDE.md step-note line; roadmap 10.4 ✅; tick 9.6's post-merge boxes
5. **Checks and commit**
   - `validation.md`
   - Commit: "Add an Obsidian MCP server and project notes"
