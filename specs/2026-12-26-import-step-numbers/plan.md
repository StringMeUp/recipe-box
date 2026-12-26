# Step 10.3: Step numbers in imported recipes: plan

The step has one commit for everything below.

1. **Import rule**
   - `app/schemas/recipe.py`: a `field_validator("steps", mode="before")` on `ImportIn` that drops number-only lines.
   - Tests in `tests/test_import.py`.
2. **Migration**
   - `alembic/versions/0005_drop_step_number_lines.py`; `alembic upgrade head` locally, then count the affected recipes again (expect 0).
   - The migration test.
3. **Docs**
   - Roadmap, `tech-stack.md`, README; tick 9.5's post-merge boxes.
4. **Checks and commit**
   - `validation.md`, `/ui-check` locally (a recipe that had numbers).
   - Commit: "Drop step-number lines from imported recipes"
