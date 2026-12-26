"""Drop lines that are only a step number from imported recipes (step 10.3).

TheMealDB sometimes writes each step number on its own line ("1", "step 1"),
and the import kept them as steps. From 10.3 the import drops them; this
cleans the recipes saved before. User recipes are left as their owners typed them.

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-26
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# The same rule as STEP_NUMBER_LINE in app/schemas/recipe.py, in Postgres' regex
# syntax (~* ignores case). Written out here so the migration never depends on app code.
STEP_NUMBER_LINE = r"^\s*(step\s*)?[0-9]+\s*[.):]?\s*$"


def upgrade() -> None:
    # Splits the steps into numbered lines, keeps the others in their order and
    # joins them again. Only rows that have such a line are touched.
    # embedding and updated_at stay: the embedded text leaves out the steps (8.2).
    op.execute(
        f"""
        UPDATE recipes
        SET steps = (
            SELECT string_agg(line, E'\\n' ORDER BY n)
            FROM regexp_split_to_table(steps, E'\\n') WITH ORDINALITY AS t(line, n)
            WHERE line !~* '{STEP_NUMBER_LINE}'
        )
        WHERE owner_id IS NULL
          AND EXISTS (
            SELECT 1 FROM regexp_split_to_table(steps, E'\\n') AS line
            WHERE line ~* '{STEP_NUMBER_LINE}'
          )
          -- A recipe made only of numbers would be left empty, so it's kept as it is.
          AND EXISTS (
            SELECT 1 FROM regexp_split_to_table(steps, E'\\n') AS line
            WHERE line !~* '{STEP_NUMBER_LINE}'
          )
        """
    )


def downgrade() -> None:
    # The removed lines can't be brought back, and the app works without them.
    pass
