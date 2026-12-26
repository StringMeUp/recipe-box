# Step 10.3: Step numbers in imported recipes: requirements

## Context
The live `/ui-check` after 9.5 found that some imported recipes show their step numbers as steps of their own. Shakshouka (`/recipes/25` live) shows 16 steps that alternate between "1" and the actual text. TheMealDB sometimes writes each number on its own line ("1", "step 1", "STEP 2"), and the import keeps every line that isn't empty. Locally, 13 of 58 imported recipes have it. You decided on 26 Dec to fix it as its own step, numbered 10.3 because it's polish ("no known bugs"), and done before 9.6, out of order like 10.1 and 10.2. The old 10.3–10.5 become 10.4–10.6.

## Scope in
- **New imports:** `ImportIn` (the body of `POST /api/recipes/import`) drops every line of `steps` that is only a step number before saving: an optional `step`, a number, an optional `.`, `)` or `:`, any case and spaces (`1`, `2.`, `step 3`, `STEP 4:`). A line where text follows the number ("1 Heat the oil") stays. It's a Pydantic `field_validator` that runs before the length check, like `video_url`'s on import. The API's shape doesn't change.
- **Recipes already saved:** migration `0005` removes the same lines from imported recipes (`owner_id IS NULL`) in plain SQL. CI's deploy runs it on Render on its own, because the start command runs `alembic upgrade head`. Its `downgrade()` does nothing, because removed lines can't be brought back.
  - `embedding` and `updated_at` stay as they are: the text that gets embedded leaves out the steps (8.2), so the vectors are still right.
- **User recipes don't change,** neither through the form nor through the migration: a user typed their steps the way they wanted them.
- **Tests:**
  - the import drops number-only lines and keeps the rest in order, with a case where text follows a number
  - steps that are only numbers give `422` (nothing left)
  - the migration: down to `0004`, a recipe with numbered lines and a user recipe saved, up to `0005`; the imported one is clean and the user's is unchanged
- **Leftovers from 9.5:** the post-merge boxes in its `validation.md`, ticked with what was seen on 26 Dec.
- **Docs:** roadmap (new 10.3 ✅, renumbering, the done-by note); `tech-stack.md` (the import's `steps` rule, the Obsidian step's new number); README (status line).

## Scope out
- Changing `n8n/import-recipes.json` (you chose the backend). n8n Cloud needs no re-import.
- Other text cleanups (HTML, odd characters) not seen on the site
- Re-importing recipes from TheMealDB

## Decisions
- **You chose:** step 10.3 before 9.6; the backend's import does the cleaning; a data migration for the saved rows.
- **Where the rule lives:** the backend owns validation (mission, Principle 1), so the import endpoint cleans what n8n sends. The n8n Code node still maps the meal, as before.
- **The migration is plain SQL** (`regexp_split_to_table` … `string_agg`), not app code, so it keeps working if the schema code changes later. The test checks that it matches the Python rule on the same lines.
- **What counts as a number line** comes from the lines actually seen: locally `step 1`/`STEP 2`, live bare `1`. `1.` and `1)` are covered because they're the same pattern.

## Secrets you set
None.
