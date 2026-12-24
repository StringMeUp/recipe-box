# Step 4.1: Recipes CRUD API: requirements

## Context
Since 3.1, users can log in and endpoints can require a login. This step adds the recipe endpoints: create, read, update and delete, with validation and owner checks. Filters, paging and favorites follow in 4.2, and the pages that use these endpoints follow in 5.1 and 5.2.

## Scope in
- `GET /api/recipes` (open): `200 {"items": [...], "total": n}`, newest first, the first 20. No query parameters yet.
- `GET /api/recipes/{id}` (open): `200` the recipe, or `404`.
- `POST /api/recipes` (login): `201` the new recipe, owned by the logged-in user.
- `PUT /api/recipes/{id}` (login, own recipe): replaces every field and returns `200` with the recipe. `404` when it doesn't exist, and `403` for someone else's recipe or an imported one.
- `DELETE /api/recipes/{id}` (login, own recipe): `204`, with `404` and `403` as for `PUT`.
- Request body for `POST` and `PUT`: `{title, description, ingredients, steps, cook_minutes, servings, image_url, tags}`. `422` when:
  - `title` is blank or longer than 200 characters, `description` is longer than 500, or `ingredients` or `steps` is blank
  - `cook_minutes` is outside 1–1440 or `servings` is outside 1–50 (both may be null)
  - `image_url` isn't an `http` or `https` address with a host
  - `tags` contains an unknown name or more than 3 different tags
- Text is trimmed before it's checked. A blank `description` or `image_url` is saved as null.
- Every answer for a recipe has `id, title, description, ingredients, steps, cook_minutes, servings, image_url, tags, owner_id, is_mine, is_favorite, created_at, updated_at`. `tags` holds names. `is_mine` and `is_favorite` describe the logged-in user and are `false` for a visitor.
- A login check that also lets visitors through, `get_optional_user`, for the open endpoints.
- Files: `schemas/recipe.py`, `services/recipes.py` (the rules), `routers/recipes.py` (thin), and the router added to `main.py`.
- Tests, each with its rows rolled back afterward:
  - every successful action, including the saved tags, the owner and a changed `updated_at`
  - `401` for create, update and delete without a login
  - `403` for updating or deleting another user's recipe or an imported one
  - `404` for reading, updating or deleting a missing recipe
  - `422` for each validation rule above
  - list: newest first, `total`, and `is_mine` and `is_favorite` for a visitor and for a logged-in user
- README: a short `curl` example for creating and reading a recipe.

## Scope out
- `tag`, `q`, `mine`, `favorites`, `limit` and `offset` for the list, `PUT /api/recipes/{id}/favorite` and `GET /api/tags` (4.2)
- The import endpoint (6.1), the frontend (5.1, 5.2)

## Decisions
- The list comes in 4.1 without filters, so every action can be tried right away. 4.2 adds the query parameters. (User's choice)
- Text is trimmed. A blank required field gives `422`, and a blank optional one becomes null. (User's choice)
- Tag names must match exactly, so `main` gives `422`. A repeated tag is saved once. (User's choice)
- `PUT` replaces the whole recipe, because the contract gives it the same body as `POST`. Missing optional fields become null.
- `404` is checked before `403`, so a missing recipe gives `404` for everyone.
- On an open endpoint, a wrong or expired token still gives `401` instead of being treated as a visitor. The frontend then sees that the login has expired, as `tech-stack.md` asks.
- `is_favorite` is read from the `favorites` table, which exists since 2.2. It stays `false` until 4.2 adds a way to set it.
- `image_url` is checked with Python's `urllib.parse` and saved exactly as typed. Pydantic's `HttpUrl` would change it, for example by adding a trailing `/`.
