from datetime import UTC

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Recipe, Tag, User, favorites
from app.schemas.recipe import RecipeIn, RecipeList, RecipeOut

PAGE_SIZE = 20


class RecipeNotFoundError(Exception):
    pass


class NotOwnerError(Exception):
    """Someone else's recipe, or an imported one, which belongs to no one."""


class UnknownTagError(Exception):
    def __init__(self, name: str):
        super().__init__(f"Unknown tag: {name}")


def list_recipes(db: Session, user: User | None) -> RecipeList:
    """The newest recipes first. Filters and paging come in step 4.2."""
    recipes = db.scalars(
        select(Recipe)
        .options(selectinload(Recipe.tags))  # all tags in one extra query
        # id breaks ties between recipes created in the same transaction
        .order_by(Recipe.created_at.desc(), Recipe.id.desc())
        .limit(PAGE_SIZE)
    ).all()
    total = db.scalar(select(func.count()).select_from(Recipe))
    favorite_ids = _favorite_ids(db, user, [recipe.id for recipe in recipes])
    return RecipeList(
        items=[_to_out(recipe, user, favorite_ids) for recipe in recipes],
        total=total,
    )


def get_recipe(db: Session, recipe_id: int, user: User | None) -> RecipeOut:
    recipe = _find(db, recipe_id)
    return _to_out(recipe, user, _favorite_ids(db, user, [recipe.id]))


def create_recipe(db: Session, data: RecipeIn, user: User) -> RecipeOut:
    recipe = Recipe(owner_id=user.id)
    _apply(db, recipe, data)
    db.add(recipe)
    db.commit()
    return get_recipe(db, recipe.id, user)


def update_recipe(db: Session, recipe_id: int, data: RecipeIn, user: User) -> RecipeOut:
    recipe = _find_own(db, recipe_id, user)
    _apply(db, recipe, data)
    # Set by hand, because SQLAlchemy only sends an UPDATE (and its onupdate)
    # when a column changed, and a change to the tags alone changes none.
    recipe.updated_at = func.now()
    db.commit()
    return get_recipe(db, recipe.id, user)


def delete_recipe(db: Session, recipe_id: int, user: User) -> None:
    # The database's cascades remove its recipe_tags and favorites rows.
    db.delete(_find_own(db, recipe_id, user))
    db.commit()


def _find(db: Session, recipe_id: int) -> Recipe:
    recipe = db.get(Recipe, recipe_id)
    if recipe is None:
        raise RecipeNotFoundError
    return recipe


def _find_own(db: Session, recipe_id: int, user: User) -> Recipe:
    recipe = _find(db, recipe_id)  # 404 first, so a missing recipe is 404 for everyone
    # An imported recipe has owner_id None, which never equals a user's id.
    if recipe.owner_id != user.id:
        raise NotOwnerError
    return recipe


def _apply(db: Session, recipe: Recipe, data: RecipeIn) -> None:
    """Copies every field from the body: PUT replaces the whole recipe."""
    recipe.title = data.title
    recipe.description = data.description
    recipe.ingredients = data.ingredients
    recipe.steps = data.steps
    recipe.cook_minutes = data.cook_minutes
    recipe.servings = data.servings
    recipe.image_url = data.image_url
    recipe.tags = _tags_by_name(db, data.tags)


def _tags_by_name(db: Session, names: list[str]) -> list[Tag]:
    tags = db.scalars(select(Tag).where(Tag.name.in_(names))).all()
    found = {tag.name for tag in tags}
    for name in names:
        if name not in found:  # exact match: "main" is not "Main"
            raise UnknownTagError(name)
    return list(tags)


def _favorite_ids(db: Session, user: User | None, recipe_ids: list[int]) -> set[int]:
    """Which of these recipes the user has saved as favorites."""
    if user is None or not recipe_ids:
        return set()
    return set(
        db.scalars(
            select(favorites.c.recipe_id).where(
                favorites.c.user_id == user.id,
                favorites.c.recipe_id.in_(recipe_ids),
            )
        )
    )


def _to_out(recipe: Recipe, user: User | None, favorite_ids: set[int]) -> RecipeOut:
    return RecipeOut(
        id=recipe.id,
        title=recipe.title,
        description=recipe.description,
        ingredients=recipe.ingredients,
        steps=recipe.steps,
        cook_minutes=recipe.cook_minutes,
        servings=recipe.servings,
        image_url=recipe.image_url,
        tags=sorted(tag.name for tag in recipe.tags),
        owner_id=recipe.owner_id,
        is_mine=user is not None and recipe.owner_id == user.id,
        is_favorite=recipe.id in favorite_ids,
        # The API's timestamps are UTC, whatever the database session's zone.
        created_at=recipe.created_at.astimezone(UTC),
        updated_at=recipe.updated_at.astimezone(UTC),
    )
