# Step 10.2: Recipe videos: plan

The step has one commit for everything below.

1. **Database and API, with tests**
   - `alembic/versions/0004_recipe_links.py`: add `video_url` and `source_url`; downgrade drops them. Model columns in `models/recipe.py`.
   - `schemas/recipe.py`: `youtube_id()`; `video_url` and `source_url` in `_RecipeFields`; `source_url` with the `http_url` validator; strict `video_url` check in `RecipeIn`, lenient (bad → null) in `ImportIn`; both in `RecipeOut`.
   - `services/recipes.py`: `_apply`, `import_recipe` and `_to_out` carry both.
   - Tests in `test_recipes.py` and `test_import.py`; the existing `test_models_match_the_migrations` checks that the migration and the model agree.

2. **Import workflow, with its test**
   - `n8n/import-recipes.json`: "To import body" adds `video_url` and `source_url` (trimmed, empty → null).
   - `frontend/src/importWorkflow.test.js`: runs the node's code on a sample meal and on one with empty links.

3. **Form and recipe page, with tests**
   - `frontend/src/youtube.js`: `youtubeId(url)`, used by the form and the page.
   - `RecipeForm.jsx`: two fields, their checks, and both in the body.
   - `RecipePage.jsx`: the "Video" section and the "View original recipe" link.
   - Tests in `RecipeForm.test.jsx` and `RecipePage.test.jsx`.

4. **Local data, docs and checks**
   - `alembic upgrade head`, `DELETE FROM recipes`, the import webhook in a loop until at least 50 recipes (at most 30 calls), "Embed recipes" run.
   - README: the links in the API and data model sections, the status line, the reset steps.
   - Run `validation.md`, tick what passes; ✅ on 10.2 in the roadmap.
   - Commit: "Add recipe videos and source links"
