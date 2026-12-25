"""Compares keyword-only, vector-only and hybrid search on the test questions (8.3).

Run from backend/, with Docker running and the model downloaded:
    python -m scripts.compare_search

It loads eval_recipes.json into recipes_test inside one transaction, embeds them
with the local model (the same text as "Embed recipes" builds), asks each question
of eval_questions.json three ways, prints how many expected recipes each way found
in its top 5, and rolls everything back. It never calls n8n or Claude.

The hybrid query is read from n8n/ask-agent.json, so this compares the query the
workflow really runs. The two halves below use the same conditions on their own.
"""

import json
import re
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text

from app.config import get_settings
from app.services.embeddings import FastEmbedder, embed_texts

BACKEND = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
WORKFLOW = BACKEND.parent / "n8n" / "ask-agent.json"


def hybrid_query() -> str:
    nodes = json.loads(WORKFLOW.read_text())["nodes"]
    query = next(n for n in nodes if n["name"] == "search_recipes")["parameters"]["query"]
    return query.replace("$1", "(:vector)").replace("$2", "(:question)")


def min_similarity(query: str) -> float:
    return float(re.search(r"<=> \(:vector\)::vector\) >= ([0-9.]+)", query).group(1))


VECTOR_ONLY = """
SELECT id FROM recipes
WHERE embedding IS NOT NULL AND 1 - (embedding <=> (:vector)::vector) >= :minimum
ORDER BY embedding <=> (:vector)::vector, id LIMIT 5
"""

KEYWORD_ONLY = """
SELECT r.id FROM recipes r,
     to_tsquery('english', replace(plainto_tsquery('english', :question)::text, '&', '|')) AS q(query)
WHERE r.search_vector @@ q.query
ORDER BY ts_rank(r.search_vector, q.query) DESC, r.id LIMIT 5
"""

BEST_SIMILARITY = "SELECT max(1 - (embedding <=> (:vector)::vector)) FROM recipes"


def document_text(recipe: dict) -> str:
    """The same labelled lines as the "Build texts" node of n8n/embed-recipes.json."""
    ingredients = ", ".join(s.strip() for s in recipe["ingredients"].split("\n") if s.strip())
    lines = [
        ("Title", recipe["title"]),
        ("Description", recipe.get("description")),
        ("Ingredients", ingredients),
        ("Tags", ", ".join(recipe["tags"])),
        ("Cooking time", f"{recipe['cook_minutes']} minutes" if recipe.get("cook_minutes") else None),
    ]
    return "\n".join(f"{label}: {value}" for label, value in lines if value)[:8000]


def test_database_url() -> str:
    database, _, _ = get_settings().database_url.rpartition("/")
    return f"{database}/recipes_test"


def main() -> None:
    recipes = json.loads((HERE / "eval_recipes.json").read_text())
    questions = json.loads((HERE / "eval_questions.json").read_text())
    hybrid = hybrid_query()
    minimum = min_similarity(hybrid)

    config = Config(str(BACKEND / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", test_database_url())
    command.upgrade(config, "head")

    print(f"Embedding {len(recipes)} recipes and {len(questions)} questions…")
    embedder = FastEmbedder()
    doc_vectors = embed_texts(embedder, [document_text(r) for r in recipes], "document")
    question_vectors = embed_texts(embedder, [q["question"] for q in questions], "query")

    engine = create_engine(test_database_url())
    with engine.connect() as db:
        transaction = db.begin()
        try:
            title_of = {}
            for recipe, vector in zip(recipes, doc_vectors):
                recipe_id = db.scalar(
                    text(
                        "INSERT INTO recipes (title, description, ingredients, steps, cook_minutes, embedding) "
                        "VALUES (:title, :description, :ingredients, :steps, :cook_minutes, "
                        "CAST(:embedding AS vector)) RETURNING id"
                    ),
                    {**{k: recipe.get(k) for k in ("title", "description", "ingredients", "steps", "cook_minutes")},
                     "embedding": str(vector)},
                )
                title_of[recipe_id] = recipe["title"]
                db.execute(
                    text("INSERT INTO recipe_tags SELECT :id, id FROM tags WHERE name = ANY(:tags)"),
                    {"id": recipe_id, "tags": recipe["tags"]},
                )

            totals = {"keyword": 0, "vector": 0, "hybrid": 0}
            expected_total = 0
            print(f"\nMinimum similarity: {minimum}. Hits in the top 5 (found / expected):\n")
            print(f"{'question':<52} {'keyword':>7} {'vector':>7} {'hybrid':>7} {'best sim':>8}")
            for question, vector in zip(questions, question_vectors):
                params = {"question": question["question"], "vector": str(vector), "minimum": minimum}
                found = {
                    "keyword": db.scalars(text(KEYWORD_ONLY), params).all(),
                    "vector": db.scalars(text(VECTOR_ONLY), params).all(),
                    "hybrid": [row.id for row in db.execute(text(hybrid), params)],
                }
                expected = set(question["expected"])
                cells = []
                for way, ids in found.items():
                    titles = [title_of[i] for i in ids]
                    if expected:
                        hits = len(expected & set(titles))
                        totals[way] += hits
                        cells.append(f"{hits}/{len(expected)}")
                    else:
                        # No recipe should come back; show how many did.
                        totals[way] += len(ids) == 0
                        cells.append(f"{len(ids)} rows")
                expected_total += len(expected) or 1
                best = db.scalar(text(BEST_SIMILARITY), params)
                print(f"{question['question'][:52]:<52} {cells[0]:>7} {cells[1]:>7} {cells[2]:>7} {best:>8.3f}")
                if expected:
                    print(f"{'':<4}hybrid top 5: {', '.join(title_of[i] for i in found['hybrid'])[:110]}")

            print(f"\n{'total (no-match question counts 1 if empty)':<52}", end="")
            for way in totals:
                print(f" {totals[way]:>3}/{expected_total:<3}", end="")
            print()
        finally:
            transaction.rollback()


if __name__ == "__main__":
    main()
