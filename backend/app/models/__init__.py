# Importing the models here registers their tables on Base.metadata,
# which Alembic compares against the migrations.
from app.models.recipe import Recipe, favorites, recipe_tags
from app.models.tag import Tag
from app.models.user import User

__all__ = ["Recipe", "Tag", "User", "favorites", "recipe_tags"]
