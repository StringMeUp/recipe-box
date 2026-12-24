from datetime import datetime
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_TAGS = 3


class RecipeIn(BaseModel):
    """The body of POST and PUT /api/recipes."""

    # Trims every string, list items included, before the length checks run,
    # so "   " fails min_length=1.
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=500)
    ingredients: str = Field(min_length=1)  # one per line
    steps: str = Field(min_length=1)  # one per line
    cook_minutes: int | None = Field(default=None, ge=1, le=1440)
    servings: int | None = Field(default=None, ge=1, le=50)
    image_url: str | None = None
    tags: list[str] = []  # names; whether they exist is checked in the service

    @field_validator("description", "image_url")
    @classmethod
    def blank_to_none(cls, value: str | None) -> str | None:
        return value or None

    @field_validator("image_url")
    @classmethod
    def http_url(cls, value: str | None) -> str | None:
        if value is not None:
            parts = urlsplit(value)
            if parts.scheme not in ("http", "https") or not parts.netloc:
                raise ValueError("must be an http or https address")
        return value

    @field_validator("tags")
    @classmethod
    def distinct_tags(cls, value: list[str]) -> list[str]:
        # dict.fromkeys drops repeats and keeps the order, like a LinkedHashSet.
        value = list(dict.fromkeys(value))
        if len(value) > MAX_TAGS:
            raise ValueError(f"at most {MAX_TAGS} tags")
        return value


class FavoriteIn(BaseModel):
    """The body of PUT /api/recipes/{id}/favorite."""

    is_favorite: bool


class RecipeOut(BaseModel):
    id: int
    title: str
    description: str | None
    ingredients: str
    steps: str
    cook_minutes: int | None
    servings: int | None
    image_url: str | None
    tags: list[str]
    owner_id: int | None
    is_mine: bool
    is_favorite: bool
    created_at: datetime
    updated_at: datetime


class RecipeList(BaseModel):
    items: list[RecipeOut]
    total: int
