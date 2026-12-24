from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Tag


def list_tags(db: Session) -> Sequence[Tag]:
    """All tags in seed order: Breakfast, Main, Starter, Dessert, Vegetarian."""
    return db.scalars(select(Tag).order_by(Tag.id)).all()
