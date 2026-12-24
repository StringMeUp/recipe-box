# Step 6.1: Recipe list and recipe page: requirements

## Context
The API can list, filter and page recipes since 4.2, and n8n fills the database since 5.1. The frontend still only shows whether the API answers. This step makes the home page the recipe list and adds a page for one recipe. Everything here is open to visitors; writing, favorites, "My recipes" and "My favorites" come in 6.2.

## Scope in
- `services/api.js`: `getTags()`, `getRecipes({ tag, q, limit, offset })` (leaves empty filters out of the query string) and `getRecipe(id)`.
- Home page `/` becomes the recipe list:
  - a card grid, newest first: image, title, short description, cooking time and tags. A card links to its recipe page. Without `image_url` the card shows a grey box of the same size.
  - a row of tag buttons from `GET /api/tags`: "All" plus each tag; the active one is highlighted
  - a search box with a "Search" button; the search runs on submit (Enter or the button)
  - `tag` and `q` live in the address (`/?tag=Dessert&q=egg`), so a reload, the back button and a shared link keep them. Changing either starts again from the first page.
  - "Load more" fetches the next 12 and adds them below. It's hidden once all `total` recipes are shown.
  - states: "Loading…" while the first page loads, a message when nothing matches, and the error message when the request fails
- Recipe page `/recipes/:id`: image (or grey box), title, description, cooking time, servings, tags, ingredients as a list and steps as a numbered list, one item per line of the text. A link back to the list. States: loading, "Recipe not found" for `404`, and the error message for other failures.
- Vitest tests:
  - `api.js`: `getRecipes` builds the query string without empty filters
  - list: shows cards; the empty and error states; a tag click and a search send the filter and put it in the address; filters in the address are used on start; "Load more" adds the next page and disappears at the end
  - recipe page: shows the details with ingredients and steps; `404` shows "Recipe not found"
- README and `LOCAL-START.md`: what the home page shows now.

## Scope out
- Creating, editing and deleting recipes, the heart button, "My recipes" and "My favorites" (6.2)
- Several tags at once, sorting, numbered pages, a debounced search

## Decisions
- The search runs on submit, not while typing. (User's choice)
- `tag` and `q` are kept in the address with React Router's `useSearchParams`. (User's choice)
- The tag filter is a row of buttons. (User's choice)
- A recipe without an image gets a grey box, so the grid stays even. (User's choice)
- A page holds 12 recipes, which fills rows of 2, 3 or 4 columns.
- The "API: connected" line goes away, and with it `checkHealth()`, which nothing else uses. When the API is down, the list's error state says so.
- Tag names come from `GET /api/tags` rather than a list in the frontend, so the backend stays the one place that knows them.
- When filters change quickly, an answer for old filters that arrives late is ignored, so the grid never shows the wrong results.
