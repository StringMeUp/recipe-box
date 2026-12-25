from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    Column,
    Computed,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    Table,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

# Link tables for the two many-to-many relationships. They have no class of
# their own: the relationships below read and write them.
recipe_tags = Table(
    "recipe_tags",
    Base.metadata,
    Column(
        "recipe_id",
        Integer,
        ForeignKey("recipes.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
    Index("recipe_tags_tag_id_idx", "tag_id"),
)

favorites = Table(
    "favorites",
    Base.metadata,
    Column(
        "user_id",
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "recipe_id",
        Integer,
        ForeignKey("recipes.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    ),
)

# Title counts most (A), then description (B), then ingredients (C) when
# ranking search results. 'english' stems words, so "eggs" matches "egg".
SEARCH_VECTOR_SQL = (
    "setweight(to_tsvector('english', title), 'A') || "
    "setweight(to_tsvector('english', coalesce(description, '')), 'B') || "
    "setweight(to_tsvector('english', ingredients), 'C')"
)


class Recipe(Base):
    __tablename__ = "recipes"
    __table_args__ = (
        CheckConstraint(
            "char_length(title) BETWEEN 1 AND 200", name="recipes_title_length"
        ),
        CheckConstraint(
            "char_length(description) <= 500", name="recipes_description_length"
        ),
        CheckConstraint("ingredients <> ''", name="recipes_ingredients_not_empty"),
        CheckConstraint("steps <> ''", name="recipes_steps_not_empty"),
        CheckConstraint(
            "cook_minutes BETWEEN 1 AND 1440", name="recipes_cook_minutes_range"
        ),
        CheckConstraint("servings BETWEEN 1 AND 50", name="recipes_servings_range"),
    )

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    # Null for an imported recipe.
    owner_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    # TheMealDB's id. Null for a user's recipe.
    external_id: Mapped[str | None] = mapped_column(Text, unique=True)
    title: Mapped[str] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    ingredients: Mapped[str] = mapped_column(Text)
    steps: Mapped[str] = mapped_column(Text)
    cook_minutes: Mapped[int | None]
    servings: Mapped[int | None]
    image_url: Mapped[str | None] = mapped_column(Text)
    # A YouTube video and the page the recipe came from (10.2).
    video_url: Mapped[str | None] = mapped_column(Text)
    source_url: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # onupdate: SQLAlchemy adds "updated_at = now()" to every UPDATE it sends.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    search_vector: Mapped[str] = mapped_column(
        TSVECTOR, Computed(SEARCH_VECTOR_SQL, persisted=True)
    )

    owner: Mapped["User | None"] = relationship(back_populates="recipes")
    tags: Mapped[list["Tag"]] = relationship(secondary=recipe_tags)


Index("recipes_created_at_idx", Recipe.created_at.desc())
Index("recipes_owner_id_idx", Recipe.owner_id)
Index("recipes_search_vector_idx", Recipe.search_vector, postgresql_using="gin")
