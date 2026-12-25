"""The Ask agent's hybrid query (8.3), read from n8n/ask-agent.json and run as n8n_rag.

The vectors are hand-made: 768 numbers that are zero except on one or two
"axes", so each recipe's cosine similarity to the question is known exactly.
"""

import json
import math
from pathlib import Path

import pytest
from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[2]
ROLE_SCRIPT = ROOT / "n8n" / "rag-role.sql"
WORKFLOW = ROOT / "n8n" / "ask-agent.json"


def hybrid_query() -> str:
    """The query of the workflow's search_recipes tool, with $n turned into (:pn) for SQLAlchemy.

    The brackets matter: SQLAlchemy doesn't see :p1 as a parameter when "::vector" follows it.
    """
    nodes = json.loads(WORKFLOW.read_text())["nodes"]
    query = next(n for n in nodes if n["name"] == "search_recipes")["parameters"]["query"]
    return query.replace("$1", "(:p1)").replace("$2", "(:p2)")


def vector(**axes: float) -> str:
    """A 768-number vector as pgvector text, e.g. vector(a0=1) or vector(a0=0.8, a1=0.6)."""
    values = [0.0] * 768
    for name, value in axes.items():
        values[int(name[1:])] = value
    return "[" + ",".join(str(v) for v in values) + "]"


QUESTION = vector(a0=1)  # Every test asks along axis 0.


@pytest.fixture
def as_n8n(db):
    db.execute(text(ROLE_SCRIPT.read_text()))
    yield db
    db.execute(text("RESET ROLE"))


def add(db, title, embedding=None, ingredients="Water", tags=()):
    recipe_id = db.scalar(
        text(
            "INSERT INTO recipes (title, ingredients, steps, embedding) "
            "VALUES (:title, :ingredients, 'Cook it.', CAST(:embedding AS vector)) RETURNING id"
        ),
        {"title": title, "ingredients": ingredients, "embedding": embedding},
    )
    for tag in tags:
        db.execute(
            text("INSERT INTO recipe_tags SELECT :id, id FROM tags WHERE name = :tag"),
            {"id": recipe_id, "tag": tag},
        )
    return recipe_id


def search(db, question, question_vector=QUESTION):
    db.execute(text("SET ROLE n8n_rag"))
    rows = db.execute(text(hybrid_query()), {"p1": question_vector, "p2": question}).mappings().all()
    db.execute(text("RESET ROLE"))
    return rows


def ids(rows):
    return [row["id"] for row in rows]


def test_found_by_both_ranks_first_and_each_half_finds_its_own(as_n8n):
    both = add(as_n8n, "Chocolate mousse", vector(a0=1))
    by_meaning = add(as_n8n, "Fridge cake", vector(a0=0.8, a1=0.6))  # similarity 0.8, no word in common
    by_words = add(as_n8n, "Chocolate biscuits", vector(a1=1))  # similarity 0, but the word matches

    rows = search(as_n8n, "chocolate")

    assert ids(rows)[0] == both
    assert set(ids(rows)) == {both, by_meaning, by_words}


def test_any_word_of_the_question_is_enough(as_n8n):
    pumpkin = add(as_n8n, "Pumpkin soup")
    quinoa = add(as_n8n, "Quinoa salad")

    assert set(ids(search(as_n8n, "pumpkin or quinoa"))) == {pumpkin, quinoa}


def test_below_the_minimum_or_without_embedding_and_no_word_is_left_out(as_n8n):
    add(as_n8n, "Lemon tart", vector(a0=0.3, a1=math.sqrt(1 - 0.3**2)))  # similarity 0.3
    add(as_n8n, "Bean stew")  # no embedding yet

    assert search(as_n8n, "something sweet") == []


def test_at_most_five_rows_numbered_one_to_five(as_n8n):
    for n in range(7):
        add(as_n8n, f"Rice bowl {n}", vector(a0=1 - n / 10, a1=math.sqrt(1 - (1 - n / 10) ** 2)))

    rows = search(as_n8n, "rice")

    assert [row["number"] for row in rows] == [1, 2, 3, 4, 5]
    assert len(set(ids(rows))) == 5


def test_a_row_has_what_the_agent_needs(as_n8n):
    recipe_id = add(
        as_n8n, "Pancakes", vector(a0=1), ingredients="Flour\nEggs", tags=("Vegetarian", "Breakfast")
    )

    (row,) = search(as_n8n, "pancakes")

    assert row["id"] == recipe_id
    assert row["title"] == "Pancakes"
    assert row["ingredients"] == "Flour\nEggs"
    assert row["tags"] == "Breakfast, Vegetarian"
    assert set(row) == {"number", "id", "title", "description", "ingredients", "cook_minutes", "tags"}


def test_no_match_gives_no_rows(as_n8n):
    add(as_n8n, "Pancakes", vector(a1=1))

    assert search(as_n8n, "how do I fix my car", vector(a5=1)) == []


def test_a_question_of_only_stop_words_is_still_found_by_meaning(as_n8n):
    pancakes = add(as_n8n, "Pancakes", vector(a0=1))

    assert ids(search(as_n8n, "what can I")) == [pancakes]
