from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.recipe import RecipeIn, RecipeList, RecipeOut
from app.services import recipes
from app.services.auth import get_current_user, get_optional_user

router = APIRouter(prefix="/recipes", tags=["recipes"])

# Ids are Postgres integers, so a larger number can't be a recipe: 422.
RecipeId = Annotated[int, Path(ge=1, le=2_147_483_647)]


@contextmanager
def http_errors() -> Iterator[None]:
    """Turns the service's errors into HTTP answers."""
    try:
        yield
    except recipes.RecipeNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recipe not found") from None
    except recipes.NotOwnerError:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "You can only change your own recipes"
        ) from None
    except recipes.UnknownTagError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from None


@router.get("", response_model=RecipeList)
def list_recipes(
    db: Session = Depends(get_db), user: User | None = Depends(get_optional_user)
) -> RecipeList:
    return recipes.list_recipes(db, user)


@router.get("/{recipe_id}", response_model=RecipeOut)
def get_recipe(
    recipe_id: RecipeId,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
) -> RecipeOut:
    with http_errors():
        return recipes.get_recipe(db, recipe_id, user)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=RecipeOut)
def create_recipe(
    body: RecipeIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> RecipeOut:
    with http_errors():
        return recipes.create_recipe(db, body, user)


@router.put("/{recipe_id}", response_model=RecipeOut)
def update_recipe(
    recipe_id: RecipeId,
    body: RecipeIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> RecipeOut:
    with http_errors():
        return recipes.update_recipe(db, recipe_id, body, user)


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(
    recipe_id: RecipeId,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    with http_errors():
        recipes.delete_recipe(db, recipe_id, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
