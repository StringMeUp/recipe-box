# Step 4.2: List, filters and favorites API: requirements

## Context
Since 4.1, recipes can be created, read, changed and deleted, and `GET /api/recipes` returns the newest 20. This step adds the list's query parameters, setting and removing favorites, and the tag list. The pages that use them follow in 5.1 and 5.2.

## Scope in
- `GET /api/recipes?tag=&q=&mine=&favorites=&limit=&offset=` (open), `200 {"items": [...], "total": n}`, newest first:
  - `tag`: only recipes with this tag. The name must match exactly; an unknown name gives `422`.
  - `q`: full-text search with `websearch_to_tsquery('english', q)` over `search_vector` (title, description, ingredients).
  - `mine=true`: only the logged-in user's recipes. `favorites=true`: only their favorites. Either one without a login gives `401`.
  - `limit` 1–50, default 20; `offset` 0 or more, default 0. Outside those, `422`.
  - Filters combine: every given filter must match. `total` counts all matches, not just the page.
  - An empty `tag` or a blank `q` is ignored, as if it weren't sent.
- `PUT /api/recipes/{id}/favorite` (login): body `{"is_favorite": true}` or `false`. Sets or removes the user's favorite and returns `200` with the recipe. `404` for a missing recipe, `422` for a body without a boolean `is_favorite`.
  - Setting a favorite twice keeps one row, and removing one that isn't there is fine. Both give `200`.
  - Any recipe can be a favorite: your own, someone else's or an imported one.
- `GET /api/tags` (open): `200` list of `{id, name}`, in seed order (by id).
- Files: `services/recipes.py` (filters, favorites), `services/tags.py`, `routers/recipes.py` and a new `routers/tags.py` (thin), `schemas/tag.py`.
- Tests, each with its rows rolled back afterward:
  - each filter alone, two filters together, `total`, and `422` for an unknown tag
  - `q`: a match in the title, description and ingredients, a stemmed word ("eggs" finds "egg"), and no match
  - `mine` and `favorites` with `401` for a visitor, and two users who see only their own
  - paging: `limit`, `offset`, the default 20, and `422` for `limit` 0 and 51 and a negative `offset`
  - favorites: set, set twice, remove, remove when not set, `401`, `404`, an imported recipe, and `is_favorite` in the list and the recipe page after setting it
  - tags: the five names in seed order
- README: `curl` examples for a filter and a favorite.

## Scope out
- The import endpoint (6.1), ask (8.1), the frontend (5.1, 5.2)
- Ranking by best match (only "Ask" ranks), matching the start of a word

## Decisions
- An unknown `tag` gives `422`, the same exact-match rule as for creating a recipe. (User's choice)
- `q` matches whole words with stemming, through `websearch_to_tsquery`, the same function "Ask" uses in 8.1. It supports `"quoted phrases"`, `or` and `-word`. `chick` doesn't find `chicken`. (User's choice)
- Results with `q` stay newest first, as the contract says. (User's choice)
- `GET /api/tags` returns the tags in seed order: Breakfast, Main, Starter, Dessert, Vegetarian. (User's choice)
- `mine=false` and `favorites=false` mean no filter.
- A `q` of only common words such as "the" becomes an empty search in Postgres and matches nothing.
- The favorite is saved with `INSERT ... ON CONFLICT DO NOTHING`, so a double click can't fail on the primary key.
