from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Path, Query, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.recipe import FavoriteIn, ImportIn, ImportOut, RecipeIn, RecipeList, RecipeOut
from app.services import recipes
from app.services.auth import get_current_user, get_optional_user, require_ingest_key
from app.services.n8n import N8nClient, get_n8n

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
    except recipes.LoginRequiredError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Log in to see your own recipes or favorites",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None
    except recipes.UnknownTagError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from None


@router.get("", response_model=RecipeList)
def list_recipes(
    tag: str | None = None,
    q: str | None = None,
    mine: bool = False,
    favorites: bool = False,
    limit: Annotated[int, Query(ge=1, le=50)] = recipes.PAGE_SIZE,
    # Capped like the ids, so a huge number gives 422 instead of a database error.
    offset: Annotated[int, Query(ge=0, le=2_147_483_647)] = 0,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
) -> RecipeList:
    with http_errors():
        return recipes.list_recipes(
            db, user, tag=tag, q=q, mine=mine, favorites_only=favorites,
            limit=limit, offset=offset,
        )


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
    background: BackgroundTasks,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    n8n: N8nClient = Depends(get_n8n),
) -> RecipeOut:
    with http_errors():
        recipe = recipes.create_recipe(db, body, user)
    # Runs after the response is sent, so saving never waits for n8n (8.2).
    background.add_task(n8n.start_embedding)
    return recipe


@router.post(
    "/import",
    status_code=status.HTTP_201_CREATED,
    response_model=ImportOut,
    responses={200: {"model": ImportOut, "description": "Already imported, unchanged"}},
    dependencies=[Depends(require_ingest_key)],
)
def import_recipe(
    body: ImportIn,
    response: Response,
    background: BackgroundTasks,
    db: Session = Depends(get_db),
    n8n: N8nClient = Depends(get_n8n),
) -> ImportOut:
    with http_errors():
        result = recipes.import_recipe(db, body)
    if result.created:
        background.add_task(n8n.start_embedding)
    else:
        response.status_code = status.HTTP_200_OK
    return result


@router.put("/{recipe_id}", response_model=RecipeOut)
def update_recipe(
    recipe_id: RecipeId,
    body: RecipeIn,
    background: BackgroundTasks,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    n8n: N8nClient = Depends(get_n8n),
) -> RecipeOut:
    with http_errors():
        recipe = recipes.update_recipe(db, recipe_id, body, user)
    background.add_task(n8n.start_embedding)
    return recipe


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(
    recipe_id: RecipeId,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    with http_errors():
        recipes.delete_recipe(db, recipe_id, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{recipe_id}/favorite", response_model=RecipeOut)
def set_favorite(
    recipe_id: RecipeId,
    body: FavoriteIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> RecipeOut:
    with http_errors():
        return recipes.set_favorite(db, recipe_id, body.is_favorite, user)
