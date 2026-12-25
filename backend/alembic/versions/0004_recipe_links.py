"""A recipe's YouTube video and the page it came from.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-25
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Both optional: the schemas check the address, the database only stores it.
    op.add_column("recipes", sa.Column("video_url", sa.Text(), nullable=True))
    op.add_column("recipes", sa.Column("source_url", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("recipes", "source_url")
    op.drop_column("recipes", "video_url")
