# Step 10.1: Redesign and search fixes: requirements

## Context
The app works, but it looks plain: blue text links, grey boxes, "Loading…" text. Clearing the search doesn't bring the full list back until you submit again, and "← All recipes" forgets your filters. This step gives every page a new look, in the style of large recipe sites such as HelloFresh (big photos, a search box at the top, tag chips, clean cards), with our own colours, logo and name, and fixes the search and navigation. Re-planned on 25 Dec (see Phase 10 in `roadmap.md`).

## Scope in
- **Look, for every page:**
  - Plus Jakarta Sans as the app's font, self-hosted (`@fontsource-variable/plus-jakarta-sans`), and our own colours: deep herb green for actions, a warm off-white background, tags in soft colours. Set once as Tailwind theme variables in `index.css`, with shared classes for buttons, inputs and cards, so pages don't repeat long class lists.
  - Inline SVG icons (search, clear, clock, servings, heart, menu, logo) in one `components/Icons.jsx`; the ♡/♥ characters go.
  - **Header:** stays at the top while scrolling, with the logo and "Recipe Box", the current page marked, "New recipe" as a button. On a phone the links move behind a menu button that opens and closes them.
  - **Footer:** one line, saying recipes come from users and TheMealDB.
  - **Home:** a hero with a headline and the large search box, the tag chips under it, then the grid.
  - **Cards:** rounded with a soft shadow, the photo zooms a little on hover, cooking time with a clock icon, tags as chips, the heart as an icon over the photo. A recipe without a photo shows a soft placeholder with a plate icon instead of a grey box.
  - **Recipe page:** a large photo with the title, a row with time, servings and tags; on desktop the ingredients in a card beside the steps, the steps with large numbers; on a phone one column.
  - **Ask page:** a heading with a short explanation, three example questions under the box, the answer in a highlighted box. Clicking an example fills the box and asks.
  - **Forms** (login, register, new and edit recipe) in the same style. No new fields or rules.
- **Search:**
  - The list updates as you type, 300 ms after the last key; Enter searches at once. While typing, the address is replaced instead of added to, so the back button doesn't step through every letter.
  - An empty box removes `q` and shows every recipe again, with no extra key.
  - A clear button (✕) in the box empties it at once.
  - The box still follows the address, for example after the back button.
- **Navigation and states:**
  - A card remembers the list it was opened from (address with its filters); the recipe page's back link ("← Back to recipes") returns there. Opened directly, it goes to `/`.
  - While loading, 8 placeholder cards in the shape of real ones (announced as "Loading recipes").
  - A count above the grid: "1 recipe" or "24 recipes" (the API's `total`).
  - Nothing matches a search or tag: "No recipes match your filters." with a "Clear filters" button that removes tag and search. Without filters the page's own empty message stays.
- **Tests (Vitest):** search after typing (fake timers), an empty box showing all recipes, the clear button, Enter searching at once, the address replaced while typing, the back link with and without a remembered list, placeholder cards, the count, "Clear filters", the phone menu opening and closing, an example question on the Ask page. Existing tests updated where text or structure changed, never weakened.
- **README:** the search, the back link and the new look described where the frontend is.

## Scope out
- Any API, backend or n8n change; videos (10.2)
- Dark mode, animations beyond hover and the loading placeholders, infinite scroll ("Load more" stays, as in `mission.md`)
- New features: ratings, checking off ingredients, sorting, more filters
- Copying HelloFresh's logo, colours, name or text

## Decisions
- **The user chose:** search as you type; a self-hosted font (Plus Jakarta Sans, picked by Claude); HelloFresh's layout as the model, not its branding.
- **Colours are Claude's pick, open to change in review:** green `#1F6F50` for buttons and links, background `#FAF7F2`, text `stone-900`. Tailwind 4 reads them from `@theme` in `index.css`, so changing one line changes the whole app.
- **Debounce in the list, not in `api.js`:** the box has its own state (what you type) and writes `q` to the address after 300 ms. The address stays the source of the request, as today. In Compose terms: a `TextField` state with a `LaunchedEffect` that `delay(300)`s before updating the ViewModel.
- **The back link uses router state** (`<Link state={{ from }}>`), not the browser's history, so it can't leave the app and it's testable.
- **Shared classes with `@layer components`** in `index.css` (`.btn-primary`, `.input`, …) instead of a component library: no new dependency, and one place to change a style.
- **The Ask page still forgets its answer** when you open a source and come back. Keeping it would need state outside the page; left out.
- *Found during the build:* the first search adds one history entry and later changes replace it, so the back button returns to the list without a search instead of leaving the app. A test checks it.
- *Found during the build:* the large step numbers are drawn by CSS (a counter in `::before`), so a step's text stays just the step, and the existing test that reads the steps stays as strict as before.
- *Found during the build:* the search box is its own component (`SearchBox.jsx`), so its typing state and timer don't make `RecipeList` longer.
- *Found in review:* the heart looked squeezed (its drawing had narrow lobes), so it's redrawn from two half circles and is larger (24 px in a 44 px button). TheMealDB's photos are square, and the first 4:3 boxes cut off a quarter of each; the photo boxes are now square, so the photos show whole.
