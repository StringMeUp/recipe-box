# Requirements — Step 6.2: Playwright MCP UI check

## Context
Unit tests (Vitest, pytest) don't show whether the running app looks right or breaks in a real browser. The user wants Claude to open the app locally before every hand-over and check that the UI is clean and nothing is broken, so problems show up before the user pushes. This is a replan: the step is inserted as 6.2 and "Recipe forms and favorites" becomes 6.3.

## Scope in
- `specs/tech-stack.md`: add Playwright MCP (`@playwright/mcp`, pinned to 0.0.88, run with `npx`) under Tools, as a local dev tool for Claude Code only.
- `specs/roadmap.md`: new step 6.2, forms and favorites renumbered to 6.3, step count 22 → 23.
- `.mcp.json`: the project's MCP server entry, visible Chromium window, isolated profile (nothing saved to disk), screenshots into `.playwright-mcp/` (git-ignored).
- `.claude/skills/ui-check/SKILL.md`: starts the app with the `run-app` skill if it isn't running, then with Playwright MCP:
  - opens every page that exists (home, a recipe page, login, register, and later pages as they are added)
  - registers a throwaway user (`ui-check-<timestamp>@example.com`), logs in and out
  - runs the main flow the current step changed
  - reads browser console errors and failed API requests
  - takes screenshots at desktop (1280×800) and phone (390×844) width and looks at them for broken layout
  - reports per page: ok, or the problem as it is. It changes no code.
- `CLAUDE.md`: workflow step 5 runs `/ui-check` for every step that touches `frontend/` or `backend/`, and its result goes in the hand-over. `validation.md` of such steps lists it.
- `README.md`: a short section on the UI check (what it needs, how to run it).

## Scope out
- A scripted Playwright test suite (`@playwright/test`), a git pre-push hook or a CI job: the check is run by Claude locally, not by git or GitHub.
- Fixing UI problems the first run finds: they are reported, and fixed in the step they belong to.
- Cleaning up the throwaway users in the local database.

## Decisions
- Its own step inside Phase 6, because it checks the frontend (user's choice), instead of a tooling step in Phase 1.
- Skill plus workflow rule, not a git hook (user's choice). Claude never pushes, so "before the push" means "before the hand-over".
- Visible browser window (user's choice, changed from headless during the step), so the user can watch the check run; screenshots and the report stay.
- The version is pinned, like n8n, so the tool doesn't change under the project during the course.
