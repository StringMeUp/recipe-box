from pydantic import BaseModel, ConfigDict, Field

from app.schemas.recipe import RecipeOut


class AskIn(BaseModel):
    """The body of POST /api/ask."""

    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=3, max_length=300)


class AskOut(BaseModel):
    # None when the AI part failed: then sources come from the keyword search.
    answer: str | None
    sources: list[RecipeOut]
