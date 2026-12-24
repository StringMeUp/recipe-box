# Step 4.1: Recipes CRUD API: plan

1. **Recipes API with tests**
   - `services/auth.py`: `get_optional_user`, sharing the token check with `get_current_user`.
   - `schemas/recipe.py`: `RecipeIn` (trimming, blanks, ranges, `image_url`, repeats removed from tags, at most 3) and `RecipeOut`, `RecipeList`.
   - `services/recipes.py`: list, get, create, update and delete, tag lookup (unknown name → error), the owner check, and `is_mine` and `is_favorite`.
   - `routers/recipes.py` turns service errors into `403`, `404` and `422`. Added to `main.py`.
   - `tests/test_recipes.py`: the cases in `requirements.md`, with helpers that log in a user and create a recipe.
   - README: a `curl` example for creating and reading a recipe.
   - Commit: "Add recipe create, read, update and delete endpoints"

2. **Wrap-up**
   - Tick `validation.md` and 4.1 in the roadmap.
   - Commit: "Mark step 4.1 done"
