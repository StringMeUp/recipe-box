# Step 5.1: Daily recipe import: plan

1. **Import endpoint with tests**
   - `config.py`: required `ingest_api_key`.
   - `schemas/recipe.py`: `ImportIn` (sharing `RecipeIn`'s field rules) and `ImportOut` (`RecipeOut` plus `created`).
   - `services/recipes.py`: `import_recipe`, using `_tags_by_name` and `get_recipe`.
   - `routers/recipes.py`: `POST /api/recipes/import` with a key check dependency; answers `201` or `200`.
   - `tests/test_import.py`: the cases in `requirements.md`. `ci.yml` and the test setup get `INGEST_API_KEY`.
   - README: a `curl` example.
   - Commit: "Add the recipe import endpoint"

2. **n8n workflow**
   - `n8n/import-recipes.json`: Schedule, Manual and Webhook triggers; the webhook's secret check with a `403` answer; 3 items → `GET random.php` → Code node to the import body → `POST /api/recipes/import`; a summary for the webhook. Addresses and keys from `$env`.
   - `docker-compose.yml`: the n8n environment.
   - README: import the workflow, run it by hand, call the webhook.
   - Commit: "Add the n8n import workflow"

3. **Wrap-up**
   - Tick `validation.md`, 5.1 and Phase 5 in the roadmap.
   - Commit: "Mark step 5.1 done"
