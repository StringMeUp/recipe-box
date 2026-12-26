# Step 10.4: Obsidian MCP: validation

Before the commit:
- [x] Stdio smoke test of `@bitbonsai/mcpvault@0.20.0` with `docs/vault`: 18 tools listed, a note written, read back and deleted, `../../README.md` refused ("Path traversal not allowed")
- [x] In Claude Code after the restart: the `obsidian` tools write a note and read it back, and list `docs/vault` (all 50 notes were written with `write_note`; `10.4 Obsidian MCP` read back; one edit with `patch_note`)
- [x] Every finished step 1.1–10.4 has a note (32); every `[[link]]` in the vault points at a note that exists (checked with a script: 50 notes, no broken link)
- [x] No secret in the vault (`gitleaks dir docs/vault`, Docker image: no leaks found)
- [x] `docs/vault/.obsidian/` is ignored by git (`git check-ignore`)
- [x] 9.6's two post-merge boxes ticked
- [x] Roadmap: 10.4 ✅
