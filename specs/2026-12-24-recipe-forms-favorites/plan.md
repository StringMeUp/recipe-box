# Step 6.3: Recipe forms and favorites: plan

The step has two commits: the spec, and one commit for everything below.

1. **Create, edit and delete with tests**
   - `services/api.js`: `createRecipe`, `updateRecipe`, `deleteRecipe`, and `fields` on `ApiError` for a `422`. Tests in `api.test.js`.
   - `components/RecipeForm.jsx` with `RecipeForm.test.jsx`: fields, tag toggles, checks on Save, server field errors.
   - `pages/NewRecipe.jsx` and `pages/EditRecipe.jsx` with tests; `App.jsx` adds `/recipes/new` and `/recipes/:id/edit` behind `RequireAuth`.
   - `RecipePage.jsx`: Edit link and in-place delete confirm for your own recipe; tests added to `RecipePage.test.jsx`.
   - Header link "New recipe".
   - Check that the important tests can fail: send while a field has an error, delete without pressing Yes, show Edit on a recipe that isn't yours.

2. **Heart, "My recipes" and "My favorites" with tests**
   - `services/api.js`: `setFavorite`, and `mine` and `favorites` in `getRecipes`. Tests in `api.test.js`.
   - `components/FavoriteButton.jsx` with tests; on `RecipeCard` (over the image, outside the link) and on `RecipePage`.
   - `components/RecipeList.jsx` from `Home.jsx`, with `mine`, `favorites`, heading and empty message as props; `Home.jsx` uses it, and the existing `Home.test.jsx` still passes. `/my-recipes` and `/favorites` behind `RequireAuth`, with tests.
   - Header links "My recipes" and "My favorites"; `Header.test.jsx` updated.
   - Check that the important tests can fail: send the same `is_favorite` instead of the opposite, let a card's heart open the recipe, forget `mine=true`.

3. **Docs, checks and commit**
   - README and `LOCAL-START.md`: what a logged-in user can do now.
   - Run `validation.md`, including `/ui-check`, and tick what passes; ✅ on 6.3 and Phase 6 in the roadmap.
   - Commit: "Add recipe forms, favorites, My recipes and My favorites"
