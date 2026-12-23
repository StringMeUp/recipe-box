# Step 1.1: Constitution: requirements

- **Branch:** `feature/phase-1-1-constitution`

## Context
A new repository for the course project, after the first topic (AI News) was dropped because its main data came from automation, so users had nothing natural to edit. Recipe Box gives users their own data to create, read, update and delete. `main` holds only `.gitignore`. Every later step needs the constitution and the rules for the coding agent.

## In scope
- `specs/mission.md`, `specs/tech-stack.md`, `specs/roadmap.md`
- `CLAUDE.md`
- A detailed `README.md` and `.env.example`

## Out of scope
- All code, Docker Compose (step 1.2), the n8n workflow (step 6.1) and Terraform (step 9.1)

## Decisions
- **Topic: Recipe Box.** Users own recipes, so CRUD is natural, "Ask" has real text to work with, and n8n has a clear job (a daily import).
- **5 tables:** `users`, `recipes`, `tags`, `recipe_tags`, `favorites`. One-to-many: user → recipes. Many-to-many: recipes ↔ tags, users ↔ recipes (favorites).
- **Ingredients and steps are plain text**, one item per line. A table for ingredients adds work and nothing the brief needs.
- **Recipes are public.** Anyone reads, a logged-in user creates, only the owner edits or deletes. No admin roles.
- **Imported recipes have no owner** and can't be edited or deleted through the API.
- **Tags are a fixed list** from a migration: Breakfast, Main, Starter, Dessert, Vegetarian. "Quick" from the first draft was dropped, because TheMealDB has no cooking time to map it from.
- **n8n imports 3 random recipes a day from TheMealDB** with the test key `1`. TheMealDB allows that key "during development of your app or for educational use". It asks for a supporter key only for apps released on an app store.
- **AI is used only in "Ask"** (Claude via the `anthropic` SDK). The import step has no AI, which keeps n8n simple.
- **20 steps inside the brief's 10 phases**, each with its own spec, branch and PR, done by Sat 2 January with Sun 3 January in reserve.
- **Same stack as before:** FastAPI, React, PostgreSQL, n8n, Render, Terraform, GitHub Actions. Render has a free plan, a Terraform provider and deploy hooks.
- **Commits in the user's name**, with no AI co-author line.
