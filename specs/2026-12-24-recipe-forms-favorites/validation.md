# Step 6.3: Recipe forms and favorites: validation

Run with `docker compose up -d --wait`, the backend and `npm run dev` running, and some imported recipes in the database.

```bash
git diff --name-only main...HEAD
cd frontend && npm test && npm run lint && npm run build
```

- [x] The diff lists only `specs/`, `README.md` and `frontend/src/` (no backend change), plus `CLAUDE.md` for the two-commit rule the user asked for in the spec commit
- [x] `npm test`, `npm run lint` and `npm run build` pass (46 tests)
- [x] Each of these makes a test fail when broken on purpose (then put back): sending while a field has an error, deleting without "Yes, delete", showing Edit on a recipe that isn't yours, sending the same `is_favorite`, a card's heart opening the recipe, leaving out `mine=true`
- [x] `/ui-check` runs clean, at desktop and phone width, with no console errors and no unexpected `4xx` or `5xx`, covering:
  - [x] the new pages: `/recipes/new`, `/recipes/:id/edit`, `/my-recipes`, `/favorites`, and the header links
  - [x] as a visitor: the four pages send you to the login page; a heart click sends you to the login page; Edit and Delete don't show
  - [x] create: Save on an empty form shows the field errors; a filled form saves and opens the new recipe, which shows on "My recipes"
  - [x] edit: the form shows the recipe's values; a change is saved and shown; an imported recipe's edit address shows "You can only edit your own recipes."
  - [x] delete: Cancel keeps the recipe; "Yes, delete" removes it and lands on "My recipes" without it
  - [x] favorite and unfavorite: a heart on a card and on the recipe page fills; the recipe shows on "My favorites" and stays after a reload and a new login; clicking again empties it and it's gone from "My favorites" after a reload
- [x] The test user's recipes are deleted after the check

`LOCAL-START.md` is kept out of git on this machine, so its update stays local and isn't in the diff.

`/ui-check` ran with user `ui-check-1798148846@example.com`. Its one recipe was deleted by the delete check, which also removed its favorite; the other favorite was removed by the unfavorite check. The only console error was `favicon.ico` 404, there since step 1.4 because the app had no favicon. `frontend/public/favicon.svg` and its link in `index.html` fix it; a reload afterwards showed no console errors. The expected `404` on `/recipes/999999` was the only other non-2xx request. Each request shows twice in dev because React's StrictMode runs effects twice; production builds don't do that.
