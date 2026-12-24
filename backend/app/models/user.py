from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Identity, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.recipe import favorites


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("email = lower(email)", name="users_email_lowercase"),
    )

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    email: Mapped[str] = mapped_column(Text, unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # passive_deletes: the database's ON DELETE CASCADE removes the rows,
    # instead of SQLAlchemy loading and deleting them one by one.
    recipes: Mapped[list["Recipe"]] = relationship(
        back_populates="owner", passive_deletes=True
    )
    favorite_recipes: Mapped[list["Recipe"]] = relationship(
        secondary=favorites, passive_deletes=True
    )
