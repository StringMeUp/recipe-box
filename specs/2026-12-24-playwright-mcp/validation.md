# Validation — Step 6.2

- [ ] `claude mcp list` (or `/mcp`) shows the `playwright` server connected after the project's `.mcp.json` is approved.
- [ ] `/ui-check` starts the app when it isn't running, and reuses it when it is.
- [ ] It opens home, a recipe page, login and register; registers, logs in and logs out; and reports console errors and failed requests (none expected on 6.1).
- [ ] It saves desktop and phone screenshots into `.playwright-mcp/`, and `git status` doesn't show them.
- [ ] A deliberately broken page is caught: temporarily make `RecipePage.jsx` throw, run `/ui-check`, see it reported, then revert (not committed).
- [ ] It changes no tracked file (`git status` clean apart from the step's own changes).
- [ ] Backend and frontend tests still pass (nothing in the app changed).
