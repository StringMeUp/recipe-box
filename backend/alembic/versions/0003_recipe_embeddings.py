"""pgvector and the recipe embedding column.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-25
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    # 768 numbers per recipe, from nomic-embed-text v1.5. Null means "not embedded
    # yet": n8n writes it (8.2), and the backend clears it when a recipe is saved.
    # Plain SQL, because SQLAlchemy has no vector type without the pgvector package.
    op.execute("ALTER TABLE recipes ADD COLUMN embedding vector(768)")
    # HNSW: an approximate nearest-neighbour index, built for cosine distance (<=>).
    op.execute(
        "CREATE INDEX recipes_embedding_idx ON recipes "
        "USING hnsw (embedding vector_cosine_ops)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX recipes_embedding_idx")
    op.execute("ALTER TABLE recipes DROP COLUMN embedding")
    op.execute("DROP EXTENSION vector")
