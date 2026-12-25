# Step 10.1: Redesign and search fixes: plan

The step has one commit for everything below.

1. **Theme and building blocks**
   - `npm install @fontsource-variable/plus-jakarta-sans`; imported in `main.jsx`.
   - `index.css`: `@theme` (font, colours) and `@layer components` (buttons, inputs, cards, chips).
   - `components/Icons.jsx`; `RecipeImage` with the plate placeholder; `TagList` and `FavoriteButton` restyled (SVG heart, same labels).

2. **Header and footer, with tests**
   - `Header.jsx`: logo, `NavLink` for the current page, "New recipe" button, phone menu with `aria-expanded`; it closes after a link is clicked. A footer in `App.jsx`.
   - `Header.test.jsx`: the menu opens and closes; the existing link tests still pass.

3. **The list: search, states, cards, with tests**
   - `RecipeList.jsx`: search box state, 300 ms debounce, `replace` while typing, Enter at once, clear button; placeholder cards; count; "Clear filters". `Home.jsx` with the hero; "My recipes" and "My favorites" keep their title.
   - `RecipeCard.jsx`: new look; the link carries `state.from`.
   - `Home.test.jsx`: the search cases with fake timers, the count, placeholders, "Clear filters"; the old "Search" button test replaced.

4. **Recipe page and Ask page, with tests**
   - `RecipePage.jsx`: hero, meta row, two columns on desktop, back link from `state.from`.
   - `Ask.jsx`: heading, example questions, styled answer.
   - Tests: the back link with and without `state.from`; an example question asks.

5. **Forms, docs and checks**
   - `AuthForm.jsx`, `RecipeForm.jsx` and the remaining pages restyled with the shared classes.
   - README: search, back link, look.
   - Run `validation.md`, tick what passes; ✅ on 10.1 in the roadmap.
   - Commit: "Redesign the app and fix the search"
