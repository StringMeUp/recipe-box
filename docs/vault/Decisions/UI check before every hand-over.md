# UI check before every hand-over

**Decision (24 Dec):** Claude runs `/ui-check` (Playwright MCP, visible browser) before handing over any step that touches the app.
**Why:** unit tests don't show whether the running app looks right or breaks in a real browser. The live check after 9.5 found the bug fixed in 10.3.

[[6.2 Playwright MCP UI check]] · [[Home]]
