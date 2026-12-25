"""The rules for "Ask" (8.4): n8n's agent answers, or a keyword search stands in.

n8n's "Ask agent" (8.3) answers {answer, recipe_ids}. The backend loads those
recipes itself, so the sources have the usual shape and is_favorite for the
user. When n8n gives nothing usable (off, down, asleep, slow or strange), the
answer is None and the sources are the best keyword matches (Principle 3).
"""

from sqlalchemy import Text, cast, func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Recipe, User
from app.schemas.ask import AskOut
from app.schemas.recipe import RecipeOut
from app.services.n8n import N8nClient
from app.services.recipes import to_out_list

FALLBACK_LIMIT = 5


def ask(db: Session, question: str, user: User, n8n: N8nClient) -> AskOut:
    agent = n8n.ask(question)
    if agent is None:
        return AskOut(answer=None, sources=keyword_search(db, question, user))
    return AskOut(answer=agent.answer, sources=recipes_by_id(db, agent.recipe_ids, user))


def recipes_by_id(db: Session, ids: list[int], user: User) -> list[RecipeOut]:
    """The recipes in the order of ids, which is the order of [1], [2], … in the answer.

    An id that no longer exists (the recipe was deleted since the search) is left out.
    """
    found = db.scalars(
        select(Recipe).where(Recipe.id.in_(ids)).options(selectinload(Recipe.tags))
    ).all()
    by_id = {recipe.id: recipe for recipe in found}
    # dict.fromkeys drops a repeated id and keeps the order, like a LinkedHashSet.
    ordered = [by_id[i] for i in dict.fromkeys(ids) if i in by_id]
    return to_out_list(db, ordered, user)


def keyword_search(db: Session, question: str, user: User) -> list[RecipeOut]:
    """At most 5 recipes matching any word of the question, best ts_rank first.

    The same rule as the Ask agent's keyword half (8.3): plainto_tsquery joins the
    words with &, which is turned into |, so one matching word is enough.
    """
    any_word = func.to_tsquery(
        "english",
        func.replace(cast(func.plainto_tsquery("english", question), Text), "&", "|"),
    )
    found = db.scalars(
        select(Recipe)
        .where(Recipe.search_vector.op("@@")(any_word))
        .options(selectinload(Recipe.tags))
        .order_by(func.ts_rank(Recipe.search_vector, any_word).desc(), Recipe.id)
        .limit(FALLBACK_LIMIT)
    ).all()
    return to_out_list(db, list(found), user)
