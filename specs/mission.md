# Mission

**Recipe Box** is a shared recipe collection. People write down their own recipes, find recipes by tag or ingredient, save favorites, and ask questions like "What can I cook with eggs in 20 minutes?". The answer links to the recipes it came from. It's for home cooks who want their recipes in one place instead of in notes, screenshots and bookmarks. It's the course project for IT 502, built step by step with spec-driven development.

## Features

- **Accounts:** register, log in and log out. Anyone can read. Writing recipes, favorites and asking need a login.
- **Recipes:** a card grid, newest first, with image, title, short description, cooking time and tags. A recipe page shows everything, including ingredients and steps.
- **My recipes:** a logged-in user creates recipes and edits or deletes their own. The form checks the input and shows clear errors.
- **Filters:** one tag, a text search in title, description and ingredients, "My recipes", "My favorites", and "Load more".
- **Favorites:** a heart on every recipe saves it to your favorites.
- **Daily import:** n8n adds 3 random recipes from TheMealDB every day, so the collection grows even before anyone writes one. Imported recipes belong to no one and can't be changed.
- **Ask:** a question gets a short answer written from the matching recipes, with links to them.
- **MCP server:** an AI assistant such as Claude Code can search recipes, read a recipe and add a recipe.

## Principles

1. The backend owns the rules. n8n only does timing, fetching and the call to the backend.
2. No duplicates: the database refuses a second imported recipe with the same TheMealDB id.
3. AI is optional. Without a key, or when the AI call fails, "Ask" shows the matching recipes without an answer.
4. Reading is open. A change needs a login, or the ingest key for n8n. Users change only their own recipes and favorites.

## Out of scope

Admin roles, password reset, email, comments, ratings, uploading images (a recipe takes an image URL), meal plans, shopping lists, personal recommendations.

## Success looks like

- The live page shows recipes, and new imported recipes appear every day without anyone starting the import by hand.
- Running the import twice with the same recipe adds no duplicate.
- A new user can register on the live site, write a recipe, edit it and delete it.
- A favorite is still there after a reload and a new login. A visitor without a login can't change anything, and a user can't change someone else's recipe.
- An answer from "Ask" links to the recipes it came from.
