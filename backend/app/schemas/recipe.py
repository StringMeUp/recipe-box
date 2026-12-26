import re
from datetime import datetime
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_TAGS = 3

# The two YouTube video links we accept; group 1 is the video's 11-character id.
_YOUTUBE_LINKS = [
    re.compile(r"https://(?:www\.)?youtube\.com/watch\?v=([A-Za-z0-9_-]{11})"),
    re.compile(r"https://youtu\.be/([A-Za-z0-9_-]{11})"),
]


# A line that is only a step number, as TheMealDB sometimes writes them (10.3):
# "1", "2.", "3)", "step 4", "STEP 5:". A number with text after it doesn't match.
STEP_NUMBER_LINE = re.compile(r"\s*(?:step\s*)?\d+\s*[.):]?\s*", re.IGNORECASE)


def without_step_numbers(steps: str) -> str:
    """The steps without lines that are only a step number."""
    return "\n".join(line for line in steps.split("\n") if not STEP_NUMBER_LINE.fullmatch(line))


def youtube_id(url: str) -> str | None:
    """The video id of a YouTube video link, or None for any other address.

    fullmatch: the whole address must fit, so "https://evil.com/?https://youtu.be/..."
    or a link with extra parts is not a video link.
    """
    for pattern in _YOUTUBE_LINKS:
        match = pattern.fullmatch(url)
        if match:
            return match.group(1)
    return None


class _RecipeFields(BaseModel):
    """The fields and rules a user's recipe and an imported one share.

    Like an open class in Kotlin that RecipeIn and ImportIn extend: both get
    these fields and their validators.
    """

    # Trims every string, list items included, before the length checks run,
    # so "   " fails min_length=1.
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    ingredients: str = Field(min_length=1)  # one per line
    steps: str = Field(min_length=1)  # one per line
    image_url: str | None = None
    video_url: str | None = None  # a YouTube video; checked in RecipeIn and ImportIn
    source_url: str | None = None  # the page the recipe came from
    tags: list[str] = []  # names; whether they exist is checked in the service

    @field_validator("image_url", "source_url")
    @classmethod
    def http_url(cls, value: str | None) -> str | None:
        value = value or None  # a blank address means none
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


class RecipeIn(_RecipeFields):
    """The body of POST and PUT /api/recipes."""

    description: str | None = Field(default=None, max_length=500)
    cook_minutes: int | None = Field(default=None, ge=1, le=1440)
    servings: int | None = Field(default=None, ge=1, le=50)

    @field_validator("description")
    @classmethod
    def blank_to_none(cls, value: str | None) -> str | None:
        return value or None

    @field_validator("video_url")
    @classmethod
    def youtube_video(cls, value: str | None) -> str | None:
        # A user can fix a wrong link, so it's refused with 422.
        value = value or None
        if value is not None and youtube_id(value) is None:
            raise ValueError("must be a YouTube video link (youtube.com/watch?v=… or youtu.be/…)")
        return value


class ImportIn(_RecipeFields):
    """The body of POST /api/recipes/import, sent by n8n."""

    external_id: str = Field(min_length=1, max_length=50)  # TheMealDB's idMeal

    @field_validator("steps", mode="before")
    @classmethod
    def drop_step_numbers(cls, value: object) -> object:
        # "before": runs ahead of the trim and min_length=1, so steps made only of
        # numbers end up empty and get 422. Anything not a string is left to Pydantic.
        return without_step_numbers(value) if isinstance(value, str) else value

    @field_validator("video_url")
    @classmethod
    def youtube_video_or_none(cls, value: str | None) -> str | None:
        # n8n can't fix a strange link from TheMealDB, so the recipe is saved without it.
        if value and youtube_id(value) is not None:
            return value
        return None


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
    video_url: str | None
    source_url: str | None
    tags: list[str]
    owner_id: int | None
    is_mine: bool
    is_favorite: bool
    created_at: datetime
    updated_at: datetime


class ImportOut(RecipeOut):
    """The recipe, and whether this call saved it (False: it already existed)."""

    created: bool


class RecipeList(BaseModel):
    items: list[RecipeOut]
    total: int
