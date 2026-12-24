"""Recipes, recipe tags and favorites.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-24
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import TSVECTOR

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Same expression as SEARCH_VECTOR_SQL in app/models/recipe.py. A migration
# keeps its own copy, so a later model change can't rewrite history.
SEARCH_VECTOR_SQL = (
    "setweight(to_tsvector('english', title), 'A') || "
    "setweight(to_tsvector('english', coalesce(description, '')), 'B') || "
    "setweight(to_tsvector('english', ingredients), 'C')"
)


def upgrade() -> None:
    op.create_table(
        "recipes",
        sa.Column("id", sa.Integer(), sa.Identity(), primary_key=True),
        sa.Column(
            "owner_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("external_id", sa.Text(), nullable=True, unique=True),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("ingredients", sa.Text(), nullable=False),
        sa.Column("steps", sa.Text(), nullable=False),
        sa.Column("cook_minutes", sa.Integer(), nullable=True),
        sa.Column("servings", sa.Integer(), nullable=True),
        sa.Column("image_url", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "search_vector",
            TSVECTOR(),
            sa.Computed(SEARCH_VECTOR_SQL, persisted=True),
            nullable=False,
        ),
        sa.CheckConstraint(
            "char_length(title) BETWEEN 1 AND 200", name="recipes_title_length"
        ),
        sa.CheckConstraint(
            "char_length(description) <= 500", name="recipes_description_length"
        ),
        sa.CheckConstraint("ingredients <> ''", name="recipes_ingredients_not_empty"),
        sa.CheckConstraint("steps <> ''", name="recipes_steps_not_empty"),
        sa.CheckConstraint(
            "cook_minutes BETWEEN 1 AND 1440", name="recipes_cook_minutes_range"
        ),
        sa.CheckConstraint("servings BETWEEN 1 AND 50", name="recipes_servings_range"),
    )
    op.create_index(
        "recipes_created_at_idx", "recipes", [sa.text("created_at DESC")]
    )
    op.create_index("recipes_owner_id_idx", "recipes", ["owner_id"])
    op.create_index(
        "recipes_search_vector_idx",
        "recipes",
        ["search_vector"],
        postgresql_using="gin",
    )

    op.create_table(
        "recipe_tags",
        sa.Column(
            "recipe_id",
            sa.Integer(),
            sa.ForeignKey("recipes.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "tag_id", sa.Integer(), sa.ForeignKey("tags.id"), primary_key=True
        ),
    )
    op.create_index("recipe_tags_tag_id_idx", "recipe_tags", ["tag_id"])

    op.create_table(
        "favorites",
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "recipe_id",
            sa.Integer(),
            sa.ForeignKey("recipes.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )


def downgrade() -> None:
    # Dropping a table also drops its indexes.
    op.drop_table("favorites")
    op.drop_table("recipe_tags")
    op.drop_table("recipes")
