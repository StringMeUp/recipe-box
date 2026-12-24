# Step 6.1: Recipe list and recipe page: validation

Run with `docker compose up -d --wait`, the backend and `npm run dev` running, and some imported recipes in the database (run the n8n workflow by hand if needed).

```bash
git diff --name-only main...HEAD
cd frontend && npm test && npm run lint && npm run build
```

- [ ] The diff lists only `specs/`, `README.md`, `LOCAL-START.md` and `frontend/src/`
- [ ] `npm test`, `npm run lint` and `npm run build` pass
- [ ] Each of these makes a test fail when broken on purpose (then put back): sending the tag, appending on "Load more", hiding "Load more" at the end
- [ ] In the browser: the grid shows recipes newest first; a tag button and a search narrow the list and show in the address; a reload keeps them; "All" clears the tag
- [ ] "Load more" adds recipes and disappears at the end (checked with more than 12 recipes, or a tag with fewer)
- [ ] A search with no match shows the empty message; with the backend stopped, the list shows the error message
- [ ] A card opens its recipe page with ingredients and steps; `/recipes/999999` shows "Recipe not found"
