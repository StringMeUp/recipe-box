from typing import Annotated

from pydantic import BaseModel, Field

from app.services.embeddings import Kind

# One text: 1–8000 characters. With at most 16 texts, one call's memory stays bounded.
Text = Annotated[str, Field(min_length=1, max_length=8000)]


class EmbeddingsIn(BaseModel):
    texts: list[Text] = Field(min_length=1, max_length=16)
    kind: Kind


class EmbeddingsOut(BaseModel):
    # One list of 768 numbers per text, in the order of the texts.
    embeddings: list[list[float]]
