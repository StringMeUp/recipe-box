# Step 6.3: Recipe forms and favorites: requirements

## Context
Since 6.1 visitors can browse the list and open a recipe, and since 3.2 users can log in. The API for writing recipes, favorites, `mine` and `favorites` exists since 4.1 and 4.2, but the frontend doesn't use it yet. This step adds the logged-in half of the app: create, edit and delete your own recipes, the heart, "My recipes" and "My favorites". The backend doesn't change.

## Scope in
- **`services/api.js`:** `createRecipe(data)`, `updateRecipe(id, data)`, `deleteRecipe(id)`, `setFavorite(id, isFavorite)`; `getRecipes` also takes `mine` and `favorites`. For a `422` with a list of field errors, `ApiError` also carries `fields`, such as `{ title: "String should have at least 1 character" }`, taken from each error's `loc`.
- **Recipe form** (`components/RecipeForm.jsx`), one column: title, description, image URL, cooking minutes and servings side by side, ingredients and steps as text areas ("one per line"), and the tags from `GET /api/tags` as toggle buttons, at most 3 (the others are disabled once 3 are on).
  - On Save the form checks the same rules as the API: title 1–200 characters, description at most 500, ingredients and steps not blank, minutes a whole number 1–1440, servings 1–50, image URL `http://` or `https://`. Each error shows under its field, and nothing is sent while there is one.
  - A `422` from the server shows its field errors at the matching fields. Any other error (such as `403` or no server) shows above the Save button.
  - Empty optional fields are sent as `null`; the button reads "Saving…" while the request runs.
- **New recipe** `/recipes/new` (login): the empty form; after saving, the new recipe's page.
- **Edit recipe** `/recipes/:id/edit` (login): the form filled with the recipe; after saving, the recipe page. For a recipe that isn't yours (someone else's or imported) it shows "You can only edit your own recipes." instead of the form; `404` shows "Recipe not found".
- **Recipe page:** for your own recipe (`is_mine`), an "Edit" link and a "Delete" button. Delete swaps the button in place for "Delete this recipe? [Yes, delete] [Cancel]". After deleting, you land on "My recipes". A failed delete shows the error there.
- **Heart** (`components/FavoriteButton.jsx`): ♥ filled when `is_favorite`, ♡ empty otherwise, with an `aria-label` "Add to favorites" / "Remove from favorites". It sits in the top-right corner of every card's image and next to the title on the recipe page.
  - Logged in: a click calls `setFavorite` and shows the answer's `is_favorite`. It is disabled while the request runs; an error leaves the heart as it was.
  - Visitor: a click goes to the login page, which returns to the page after login.
  - On a card, clicking the heart doesn't open the recipe.
- **"My recipes"** `/my-recipes` and **"My favorites"** `/favorites` (login): the home list (tag buttons, search, grid, "Load more", states) with `mine=true` or `favorites=true`, a heading, and their own empty message ("You haven't written a recipe yet." with a link to "New recipe"; "No favorites yet."). The list moves from `Home.jsx` into `components/RecipeList.jsx`, which all three pages use.
- **Header**, when logged in: links "New recipe", "My recipes" and "My favorites" before the email and "Log out".
- **Vitest tests:**
  - `api.js`: `getRecipes` sends `mine` and `favorites`; `ApiError.fields` from a `422`
  - form: a blank title and a bad image URL show errors and send nothing; a valid form sends the right body (numbers as numbers, blanks as `null`, chosen tags); a server `422` shows at its field; a fourth tag can't be chosen
  - new and edit: saving creates or updates and goes to the recipe page; edit shows the recipe's values; someone else's recipe shows the message, not the form
  - delete: Cancel sends nothing; Yes deletes and goes to "My recipes"; Edit and Delete are hidden for a recipe that isn't yours
  - heart: a click sends the opposite of `is_favorite` and shows the answer; a visitor goes to `/login`; a click on a card's heart stays on the list
  - "My recipes" and "My favorites" send `mine=true` and `favorites=true` and show their empty messages
- **README and `LOCAL-START.md`:** what a logged-in user can do now.

## Scope out
- Any backend change; the API in `tech-stack.md` stays as it is
- Image uploads, a preview of the image URL, drafts, undo after delete
- Removing a card from "My favorites" at once when its heart is clicked off (it goes at the next load)
- Combining "mine" and "favorites" on one page

## Decisions
- The form is one column, with each error under its field. (User's choice)
- The heart is on every card and on the recipe page; a visitor's click goes to the login page. (User's choice)
- "My recipes" and "My favorites" are their own pages that reuse the home list, so they keep tags, search and "Load more". (User's choice)
- Delete is confirmed in place, without a browser popup or a modal. (User's choice)
- The form checks the rules itself (with `noValidate`, so the browser's own bubbles don't appear) because errors must be clear and in place. The backend still checks them too: it owns the rules, and its `422` is shown when the two ever disagree.
- The card's heart is a button next to the card's link, placed over the image, not inside the link: a button inside a link is invalid HTML and would open the recipe on click.
- The heart waits for the server's answer instead of changing first, so it never shows a state the server refused.
- A card that was unfavorited on "My favorites" stays until the next load, so a mistaken click can be undone with a second one.
- The spec folder uses today's date (24 Dec), the day it was written, as CLAUDE.md and step 1.6 say, not the roadmap's planned day (29 Dec).
