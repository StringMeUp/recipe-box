# Step 4.2: List, filters and favorites API: plan

1. **Filters and paging with tests**
   - `services/recipes.py`: `list_recipes` takes `tag`, `q`, `mine`, `favorites`, `limit` and `offset`, builds one `WHERE` for both the page and `total`, and raises `UnknownTagError` and a new `LoginRequiredError`.
   - `routers/recipes.py`: the query parameters with their ranges, and `401` for `LoginRequiredError`.
   - `tests/test_recipe_filters.py`: the filter, search and paging cases in `requirements.md`.
   - README: a `curl` example for a filter.
   - Commit: "Add filters and paging to the recipe list"

2. **Favorites and tags with tests**
   - `services/recipes.py`: `set_favorite`. `routers/recipes.py`: `PUT /api/recipes/{id}/favorite` with a `FavoriteIn` body.
   - `schemas/tag.py`, `services/tags.py`, `routers/tags.py`, added to `main.py`.
   - `tests/test_favorites.py` and `tests/test_tags.py`: the cases in `requirements.md`, including `favorites=true` in the list.
   - README: a `curl` example for a favorite and the tags.
   - Commit: "Add favorites and the tag list"

3. **Wrap-up**
   - Tick `validation.md` and 4.2 and Phase 4 in the roadmap.
   - Commit: "Mark step 4.2 done"
