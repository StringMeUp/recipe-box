# Step 6.1: Recipe list and recipe page: plan

1. **Recipe list and recipe page with tests**
   - `services/api.js`: `getTags`, `getRecipes`, `getRecipe`; remove `checkHealth`. Test for the query string in `api.test.js`.
   - `components/RecipeCard.jsx`: one card, with the grey box when there's no image.
   - `pages/Home.jsx`: tag buttons, search form, grid, "Load more" and the three states, with filters in the address. `Home.test.jsx` replaced with the list tests.
   - `pages/RecipePage.jsx` with `RecipePage.test.jsx`. `App.jsx` adds `/recipes/:id`.
   - Check that the important tests can fail: send no tag, don't append on "Load more", show "Load more" at the end.
   - README and `LOCAL-START.md`: what the pages show and how to try them.
   - Commit: "Add the recipe list and recipe page"

2. **Wrap-up**
   - Tick `validation.md`, and 6.1 in the roadmap.
   - Commit: "Mark step 6.1 done"
