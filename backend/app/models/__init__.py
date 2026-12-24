# Importing the models here registers their tables on Base.metadata,
# which Alembic compares against the migrations.
from app.models.tag import Tag
from app.models.user import User

__all__ = ["Tag", "User"]
