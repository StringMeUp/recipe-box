---
name: ui-check
description: Open the running Recipe Box in a visible Chromium window with Playwright MCP, click through every page, read console errors and failed requests, and take desktop and phone screenshots, then report what is clean or broken. Use before every hand-over that touches frontend/ or backend/, or when asked to check the UI.
---

# UI check with Playwright MCP

This skill only looks and reports. It never edits code; problems are fixed in the step they belong to.

## Steps

1. **App running:** if `curl -s localhost:8000/api/health` and `curl -s -o /dev/null -w '%{http_code}' localhost:5173` don't both answer (`{"status":"ok"}` and `200`), start it with the `run-app` skill and wait as it describes.
2. **Browser:** use the `playwright` MCP server tools (`browser_navigate`, `browser_snapshot`, `browser_click`, `browser_type`, `browser_resize`, `browser_take_screenshot`, `browser_console_messages`, `browser_network_requests`). If a tool says the browser isn't installed, run `npx -y @playwright/mcp@0.0.88 install-browser chromium` once. If the tools are missing, tell the user to approve the project's `.mcp.json` server with `/mcp` and stop.
3. **Every page, at desktop width (1280×800):**
   - home `/`: the card grid shows recipes; try one tag filter, one search and "Load more" when it's shown
   - a recipe page: open the first card; title, ingredients and steps show
   - a missing recipe, `/recipes/999999`: a clear "not found" state, not a blank page
   - `/register` and `/login`
   - every page added since step 6.1 (look at the routes in `frontend/src/App.jsx`)
4. **Login flow:** register `ui-check-<unix time>@example.com` with password `ui-check-pass`, log in, check the page shows you as logged in, open the pages that need a login, then log out.
5. **The current step's flow:** read the step's `requirements.md` and try what it added or changed, as a user would.
6. **Errors:** after each page, read `browser_console_messages` at level `error` and `browser_network_requests`. Any console error, a `4xx` the page didn't expect, or a `5xx` is a problem.
7. **Screenshots:** take a full-page screenshot of each page at 1280×800, then `browser_resize` to 390×844 and take them again. Name them `<page>-desktop.png` and `<page>-phone.png`; they go into `.playwright-mcp/`, which git ignores. Look at each one: overlapping or cut-off text, content wider than the screen, missing images shown as broken icons, unreadable contrast, empty areas where content should be.
8. **Close** the browser with `browser_close`. Leave the app running if it was running before; if this skill started it, say so and leave stopping it to the user.

## Report

A short table, one row per page: page, desktop, phone, console/network, result (`ok` or the problem as it is, with the screenshot file name). Then one line: **UI clean** or **UI has problems**, with the count. Don't soften problems and don't call something fine that you didn't open.
