# Validation — Step 6.2

- [x] `claude mcp list` (or `/mcp`) shows the `playwright` server connected after the project's `.mcp.json` is approved.
- [x] `/ui-check` starts the app when it isn't running, and reuses it when it is.
- [x] It opens home, a recipe page, login and register; registers, logs in and logs out; and reports console errors and failed requests (none expected on 6.1).
- [x] It saves desktop and phone screenshots into `.playwright-mcp/`, and `git status` doesn't show them.
- [x] A deliberately broken page is caught: temporarily make `RecipePage.jsx` throw, run `/ui-check`, see it reported, then revert (not committed).
- [x] It changes no tracked file (`git status` clean apart from the step's own changes).
- [x] Backend and frontend tests still pass (nothing in the app changed).
