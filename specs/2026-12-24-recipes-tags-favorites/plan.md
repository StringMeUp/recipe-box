# Step 2.2: Recipes, recipe tags and favorites: plan

Already on the branch: the phase 1 tick copied from `feature/phase-1-7-mark-done`, and the CI box ticked in the 2.1 validation.

1. **Schema with tests**
   - `app/models/recipe.py`: `Recipe` with the columns, check constraints, `search_vector` as a `Computed` `TSVECTOR` column, indexes and `updated_at` with `onupdate`.
   - `recipe_tags` and `favorites` as tables in `app/models/`, and the relationships on `Recipe` and `User`, with `passive_deletes=True` so the database does the cascades. `app/models/__init__.py` imports them.
   - `alembic/versions/0002_recipes_tags_favorites.py`, written by hand, matching the models. Check `upgrade head`, `downgrade base`, `upgrade head` and `alembic check` on `recipes`.
   - `tests/test_recipe_schema.py`: the cases in `requirements.md`. Check that each test can fail: remove the constraint, cascade or weight on purpose, see it fail, put it back.
   - Commit: "Add recipes, recipe tags and favorites tables"

2. **Wrap-up**
   - README: no new commands. Only update it if something in it is now wrong.
   - Tick `validation.md`, and 2.2 and phase 2 in the roadmap.
   - Commit: "Mark step 2.2 and phase 2 done"
