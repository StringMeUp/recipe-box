from datetime import UTC

from sqlalchemy import delete, func, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, selectinload

from app.models import Recipe, Tag, User, favorites
from app.schemas.recipe import ImportIn, ImportOut, RecipeIn, RecipeList, RecipeOut

PAGE_SIZE = 20


class RecipeNotFoundError(Exception):
    pass


class NotOwnerError(Exception):
    """Someone else's recipe, or an imported one, which belongs to no one."""


class LoginRequiredError(Exception):
    """A filter for "my" recipes or favorites, asked for without a login."""


class UnknownTagError(Exception):
    def __init__(self, name: str):
        super().__init__(f"Unknown tag: {name}")


def list_recipes(
    db: Session,
    user: User | None,
    *,
    tag: str | None = None,
    q: str | None = None,
    mine: bool = False,
    favorites_only: bool = False,
    limit: int = PAGE_SIZE,
    offset: int = 0,
) -> RecipeList:
    """The newest recipes first, one page of them, with every given filter applied."""
    if (mine or favorites_only) and user is None:
        raise LoginRequiredError

    # One list of conditions, used for both the page and the total.
    conditions = []
    if tag:  # an empty tag means no filter
        if db.scalar(select(Tag.id).where(Tag.name == tag)) is None:
            raise UnknownTagError(tag)
        conditions.append(Recipe.tags.any(Tag.name == tag))
    if q and q.strip():  # a blank search means no filter
        # @@ asks whether the stored tsvector matches the query. 'english'
        # stems the words the same way search_vector was built.
        conditions.append(
            Recipe.search_vector.op("@@")(func.websearch_to_tsquery("english", q))
        )
    if mine:
        conditions.append(Recipe.owner_id == user.id)
    if favorites_only:
        conditions.append(
            Recipe.id.in_(
                select(favorites.c.recipe_id).where(favorites.c.user_id == user.id)
            )
        )

    recipes = db.scalars(
        select(Recipe)
        .where(*conditions)
        .options(selectinload(Recipe.tags))  # all tags in one extra query
        # id breaks ties between recipes created in the same transaction
        .order_by(Recipe.created_at.desc(), Recipe.id.desc())
        .limit(limit)
        .offset(offset)
    ).all()
    total = db.scalar(select(func.count()).select_from(Recipe).where(*conditions))
    return RecipeList(items=to_out_list(db, recipes, user), total=total)


def to_out_list(db: Session, recipes: list[Recipe], user: User | None) -> list[RecipeOut]:
    """The recipes in the API's shape, in the same order, with is_favorite for the user."""
    favorite_ids = _favorite_ids(db, user, [recipe.id for recipe in recipes])
    return [_to_out(recipe, user, favorite_ids) for recipe in recipes]


def get_recipe(db: Session, recipe_id: int, user: User | None) -> RecipeOut:
    recipe = _find(db, recipe_id)
    return _to_out(recipe, user, _favorite_ids(db, user, [recipe.id]))


def create_recipe(db: Session, data: RecipeIn, user: User) -> RecipeOut:
    recipe = Recipe(owner_id=user.id)
    _apply(db, recipe, data)
    db.add(recipe)
    db.commit()
    return get_recipe(db, recipe.id, user)


def import_recipe(db: Session, data: ImportIn) -> ImportOut:
    """Saves an imported recipe once. A second call with its external_id changes nothing."""
    tags = _tags_by_name(db, data.tags)  # before the insert: an unknown tag saves nothing
    # ON CONFLICT DO NOTHING lets the database decide, so two imports of the
    # same meal at once still make one row. RETURNING gives the new id, or
    # nothing when the row already existed.
    new_id = db.scalar(
        insert(Recipe)
        .values(
            external_id=data.external_id,
            title=data.title,
            ingredients=data.ingredients,
            steps=data.steps,
            image_url=data.image_url,
            video_url=data.video_url,
            source_url=data.source_url,
        )  # owner_id stays null: an imported recipe belongs to no one
        .on_conflict_do_nothing(index_elements=[Recipe.external_id])
        .returning(Recipe.id)
    )
    if new_id is None:
        existing_id = db.scalar(select(Recipe.id).where(Recipe.external_id == data.external_id))
        return ImportOut(**get_recipe(db, existing_id, None).model_dump(), created=False)

    db.get(Recipe, new_id).tags = tags
    db.commit()
    return ImportOut(**get_recipe(db, new_id, None).model_dump(), created=True)


def update_recipe(db: Session, recipe_id: int, data: RecipeIn, user: User) -> RecipeOut:
    recipe = _find_own(db, recipe_id, user)
    _apply(db, recipe, data)
    # Set by hand, because SQLAlchemy only sends an UPDATE (and its onupdate)
    # when a column changed, and a change to the tags alone changes none.
    recipe.updated_at = func.now()
    # The old vector describes the old text, so it goes in the same transaction.
    # n8n's "Embed recipes" makes a new one (8.2). Plain SQL, because the model
    # doesn't map the column.
    db.execute(text("UPDATE recipes SET embedding = NULL WHERE id = :id"), {"id": recipe.id})
    db.commit()
    return get_recipe(db, recipe.id, user)


def delete_recipe(db: Session, recipe_id: int, user: User) -> None:
    # The database's cascades remove its recipe_tags and favorites rows.
    db.delete(_find_own(db, recipe_id, user))
    db.commit()


def set_favorite(db: Session, recipe_id: int, is_favorite: bool, user: User) -> RecipeOut:
    """Saves or removes the user's favorite. Any recipe can be a favorite."""
    _find(db, recipe_id)  # 404 for a missing recipe
    if is_favorite:
        # Saving it twice keeps one row instead of failing on the primary key.
        db.execute(
            insert(favorites)
            .values(user_id=user.id, recipe_id=recipe_id)
            .on_conflict_do_nothing()
        )
    else:
        # Deleting a row that isn't there simply deletes nothing.
        db.execute(
            delete(favorites).where(
                favorites.c.user_id == user.id, favorites.c.recipe_id == recipe_id
            )
        )
    db.commit()
    return get_recipe(db, recipe_id, user)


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
    recipe.video_url = data.video_url
    recipe.source_url = data.source_url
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
        video_url=recipe.video_url,
        source_url=recipe.source_url,
        tags=sorted(tag.name for tag in recipe.tags),
        owner_id=recipe.owner_id,
        is_mine=user is not None and recipe.owner_id == user.id,
        is_favorite=recipe.id in favorite_ids,
        # The API's timestamps are UTC, whatever the database session's zone.
        created_at=recipe.created_at.astimezone(UTC),
        updated_at=recipe.updated_at.astimezone(UTC),
    )
