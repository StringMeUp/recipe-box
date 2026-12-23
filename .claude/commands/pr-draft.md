---
description: Draft a PR title and description for the current branch, without opening the PR
---

Draft a pull request title and description for the current branch. Do not run `gh pr create`, `git push`, or open the PR yourself — CLAUDE.md reserves that for the user. Only output the drafted text so it can be pasted in.

Steps:

1. Find the base branch (`main`) and confirm the current branch is a `feature/phase-<N>-<M>-<name>` branch, per CLAUDE.md's workflow.
2. Look at what actually changed: `git log main..HEAD --oneline` and `git diff main...HEAD --stat`.
3. Find this step's spec folder under `specs/` (matching the branch's step number and name) and read its `requirements.md` and `validation.md` if present — they're the source for "why" and for the test plan.
4. Draft:
   - **Title**: under 70 characters, imperative mood, naming the step (e.g. "Add recipe list and recipe page (step 5.1)").
   - **Body**:
     - `## Summary` — 2-4 bullets on what changed and why, drawn from the commits and `requirements.md`'s Context/Decisions, not just a restatement of filenames.
     - `## Test plan` — a checklist drawn from `validation.md` if it exists, otherwise the manual checks a reviewer would actually run.
     - End with the line: `🤖 Generated with [Claude Code](https://claude.com/claude-code)`
5. Print the title and body as plain text, ready to paste into `gh pr create --title "..." --body "..."` or the GitHub UI. Do not call any tool that pushes or creates the PR.
