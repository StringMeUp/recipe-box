from pydantic import BaseModel, ConfigDict


class TagOut(BaseModel):
    # Lets the router return Tag objects; Pydantic reads their attributes.
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
