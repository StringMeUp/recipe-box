# Step 2.1: Users and tags: requirements

## Context
The first tables. Phase 2 makes the whole schema with Alembic migrations. This step adds `users` and `tags`, and step 2.2 adds recipes, recipe tags and favorites. No endpoint uses these tables yet. Login comes in 3.1 and `GET /api/tags` in 4.2.

## Scope in
- SQLAlchemy models in `app/models/`: `User` and `Tag`, imported in `app/models/__init__.py` so Alembic sees them.
- One migration that creates both tables and inserts the five tags:
  - `users`: `id` identity, `email` text not null, unique, with a check that `email = lower(email)`, `password_hash` text not null, `created_at` timestamptz not null, default `now()`
  - `tags`: `id` identity, `name` text not null, unique
  - seed: `Breakfast`, `Main`, `Starter`, `Dessert`, `Vegetarian`
  - `downgrade` drops both tables
- Tests get their tables from the migrations: at the start of a test run, `recipes_test` is migrated down to empty and back up to head.
- Each database test runs inside a transaction that is rolled back afterward, so tests don't see each other's rows.
- Tests:
  - a second user with the same email is refused
  - an email with capital letters is refused by the check
  - exactly the five tags are there after the migration
  - the models and the migrations describe the same schema (Alembic's compare finds no differences)

## Scope out
- `recipes`, `recipe_tags`, `favorites` (2.2)
- Registering, password hashing and lower-casing an email before saving (3.1)
- Any endpoint, and frontend changes

## Decisions
- Migrations, not `create_all`, build the test schema, so the tests check what production runs. (User's choice)
- Models and the migration are added together. (User's choice) The migration is written by hand, and a test checks that it still matches the models.
- The lower-case rule is a database check, as the spec says. In 3.1 the API lower-cases the email before saving, so users never see this error.
- `env.py` uses a database URL that the Alembic config already holds, which is how the tests point it at `recipes_test`. Otherwise it uses the settings, as now.
- The branch starts from `main`, without the 1.7 roadmap tick, which is still on `feature/phase-1-7-mark-done`.
