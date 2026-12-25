# Step 10.1: Redesign and search fixes: validation

Run with `docker compose up -d --wait`, the backend and the frontend running.

```bash
git diff --name-only main...HEAD
cd frontend && npm test && npm run lint && npm run build
```

- [x] The diff lists only `specs/`, `README.md`, `frontend/src/`, `frontend/package.json` and `frontend/package-lock.json` (and the replan commit's files)
- [x] `npm test`, `npm run lint` and `npm run build` pass, the new tests included
- [x] Each of these makes a test fail when broken on purpose (then put back): the empty box not removing `q`, the debounce removed (a request per key), the back link ignoring `state.from`
- [x] By hand: type "chicken", erase it, and the full list is back without a key; the back button after a search doesn't step through letters
- [x] By hand: open a recipe from `/?tag=Dessert&q=cake`; "← Back to recipes" returns to that filtered list
- [x] The font loads from the app itself (no request to another site for it)
- [x] `/ui-check` runs clean at desktop and phone width: every page, the phone menu, the search, a recipe page, the Ask page with an example question

`npm test`: 69 pass (14 new, 1 replaced: 8 for the search and list states, 2 for the back link, 1 for the card's state, 2 for the header menu and current page, plus the Ask example; the old "Search" button test replaced and the heart test now checks `aria-pressed` instead of the ♥ character). `npm run lint` and `npm run build` are clean. Breaking the empty-box rule, the debounce and the back link each made exactly one test fail. In the browser: typing "chicken" sent one request (8 recipes) and added one history entry; erasing it brought back all 52 with no key; `/?tag=Dessert&q=cake` showed "No recipes match your filters." with "Clear filters"; a card from `/?tag=Dessert&q=chocolate` led back to that list with "chocolate" still in the box. The font came only from `localhost:5173`. `/ui-check` at 1280×800 and 390×844: home, the empty state, a recipe page, `/recipes/999999`, register, Ask (an example question), the phone menu, My recipes through the menu, and the new-recipe form; no console errors but the expected `404`s on `/recipes/999999`, nothing wider than the screen. The check found the search placeholder cut off on a phone; it's now "Search dishes or ingredients". Ask answered with the keyword fallback: the "Ask agent" run in n8n was still running after the backend's 30-second timeout, so the fallback worked as designed; the hang is in n8n/Claude, not in this step. The check user was deleted.
