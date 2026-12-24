# Step 6.3: Recipe forms and favorites: validation

Run with `docker compose up -d --wait`, the backend and `npm run dev` running, and some imported recipes in the database.

```bash
git diff --name-only main...HEAD
cd frontend && npm test && npm run lint && npm run build
```

- [ ] The diff lists only `specs/`, `README.md` and `frontend/src/` (no backend change)
- [ ] `npm test`, `npm run lint` and `npm run build` pass
- [ ] Each of these makes a test fail when broken on purpose (then put back): sending while a field has an error, deleting without "Yes, delete", showing Edit on a recipe that isn't yours, sending the same `is_favorite`, a card's heart opening the recipe, leaving out `mine=true`
- [ ] `/ui-check` runs clean, at desktop and phone width, with no console errors and no unexpected `4xx` or `5xx`, covering:
  - [ ] the new pages: `/recipes/new`, `/recipes/:id/edit`, `/my-recipes`, `/favorites`, and the header links
  - [ ] as a visitor: the four pages send you to the login page; a heart click sends you to the login page; Edit and Delete don't show
  - [ ] create: Save on an empty form shows the field errors; a filled form saves and opens the new recipe, which shows on "My recipes"
  - [ ] edit: the form shows the recipe's values; a change is saved and shown; an imported recipe's edit address shows "You can only edit your own recipes."
  - [ ] delete: Cancel keeps the recipe; "Yes, delete" removes it and lands on "My recipes" without it
  - [ ] favorite and unfavorite: a heart on a card and on the recipe page fills; the recipe shows on "My favorites" and stays after a reload and a new login; clicking again empties it and it's gone from "My favorites" after a reload
- [ ] The test user's recipes are deleted after the check
