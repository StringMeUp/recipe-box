# Requirements — Step 1.5: PR draft command

## Context
The user kept having to ask for a PR title and description by hand after finishing a step. This step adds a project slash command that drafts both from the branch's own commits and spec folder, so the user only has to type `/pr-draft` and paste the result.

## Scope in
- `.claude/commands/pr-draft.md`: a project-level Claude Code slash command.
- It reads `git log main..HEAD` and `git diff main...HEAD --stat`, plus the step's `requirements.md`/`validation.md` under `specs/` if one exists, and prints a title (under 70 characters) and a body (`## Summary`, `## Test plan`, the Claude Code attribution line).
- It never runs `git push` or `gh pr create` — CLAUDE.md reserves opening a PR for the user, and this step doesn't change that rule.

## Scope out
- Any change to how commits are made, or to CLAUDE.md's push/PR rules.
- Auto-posting the draft anywhere (e.g. as a GitHub PR body via `gh`) — it only prints text for the user to paste.

## Decisions
- Tracked as its own roadmap step (1.5) and its own branch/PR, like any other step, per the user's request, even though it's tooling rather than app code.
- Branch follows the usual `feature/phase-<N>-<M>-<name>` pattern for consistency, rather than a separate `chore/...` scheme.
