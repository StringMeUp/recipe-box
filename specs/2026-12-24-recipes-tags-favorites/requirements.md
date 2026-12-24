# Step 2.2: Recipes, recipe tags and favorites: requirements

## Context
The last step of phase 2. It adds the other three tables from `tech-stack.md`, so that phase 4 can build the recipe API on them. Still no endpoints. It also carries two ticks over from earlier steps: phase 1 ✅ in the roadmap and the CI box for 2.1.

## Scope in
- Models `Recipe`, plus the link tables `recipe_tags` and `favorites`, in `app/models/`.
- Relationships: `Recipe.owner` ↔ `User.recipes`, `Recipe.tags` (through `recipe_tags`), `User.favorite_recipes` (through `favorites`). The relationships leave deleting to the database's cascades.
- Migration `0002`:
  - `recipes`: the columns from `tech-stack.md`. `owner_id` → `users` on delete cascade, nullable. `external_id` unique, nullable. `created_at` and `updated_at` default `now()`.
  - Check constraints: `title` 1–200 characters, `description` at most 500, `ingredients` and `steps` not empty, `cook_minutes` 1–1440, `servings` 1–50 (each may be null where the spec allows it).
  - `search_vector`: a generated, stored `tsvector` with the `english` configuration, weighted title `A`, description `B`, ingredients `C`, with a GIN index.
  - `recipe_tags (recipe_id, tag_id)`: both together the primary key. `recipe_id` cascades on delete; `tag_id` doesn't.
  - `favorites (user_id, recipe_id, created_at)`: both ids together the primary key, both cascade on delete.
  - Indexes: `recipes(created_at DESC)`, `recipes(owner_id)`, `recipe_tags(tag_id)`.
  - `downgrade` drops the three tables.
- `updated_at` is set to `now()` by the model on every update.
- Tests:
  - a second recipe with the same `external_id` is refused, and several recipes without one are fine
  - each check constraint refuses a value just outside its limit and accepts one at the limit
  - a recipe with two tags is read back with both; one tag is shared by two recipes
  - two users favorite the same recipe; the same favorite twice is refused
  - deleting a user deletes their recipes and favorites, but not imported recipes or other users' favorites
  - deleting a recipe deletes its tag links and favorites, but not the tags
  - `search_vector` finds "eggs" in the ingredients by the query "egg", and a title match ranks above an ingredient match
  - updating a recipe changes `updated_at`
  - models still match the migrations (the 2.1 test)
- Roadmap: phase 1 ✅ (copied from the unpushed `feature/phase-1-7-mark-done`), and the CI box ticked in the 2.1 validation.

## Scope out
- At most 3 tags per recipe, `image_url` being `http`/`https`, an unknown tag giving `422`: these are API rules for 4.1.
- `is_mine`, `is_favorite`, filters and paging (4.2)
- Any endpoint, and frontend changes

## Decisions
- Full-text search uses `english`, so words are stemmed ("eggs" → "egg"), with weights title > description > ingredients for ranking. (User's choice)
- The limits are database checks as well as, later, Pydantic validation in 4.1. 4.1 gives the clear `422`; the database stops anything that gets past it. (User's choice)
- `ingredients` and `steps` also refuse empty text. The spec calls them required, so empty text counts as missing.
- `updated_at` uses SQLAlchemy's `onupdate`, not a database trigger. All writes go through the backend. (User's choice)
- Deleting a tag that a recipe uses is refused. Tags are a fixed list, so nothing should delete one.
