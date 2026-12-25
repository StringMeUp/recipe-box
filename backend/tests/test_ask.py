"""POST /api/ask (8.4): n8n's answer with its recipes, or the keyword fallback.

Every test gets the fake n8n client from conftest.py. fake_n8n.agent_answer is
what "Ask agent" answers; None stands for an n8n that failed, slept or timed out.
"""

import pytest

from app.config import get_settings
from app.main import app
from app.services.n8n import AgentAnswer, N8nClient, get_n8n
from tests.test_recipes import login_as, recipe_body

URL = "/api/ask"


@pytest.fixture
def ana(client):
    return login_as(client)


def create(client, headers, title, ingredients="Water", **changes):
    body = recipe_body(title=title, ingredients=ingredients, description=None, tags=[], **changes)
    return client.post("/api/recipes", json=body, headers=headers).json()["id"]


def ask(client, headers, question):
    response = client.post(URL, json={"question": question}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def titles(data):
    return [recipe["title"] for recipe in data["sources"]]


# --- n8n answers ----------------------------------------------------------------


def test_the_answer_comes_with_its_recipes_in_n8ns_order(client, ana, fake_n8n):
    soup = create(client, ana, "Pumpkin soup")
    cake = create(client, ana, "Carrot cake")
    stew = create(client, ana, "Bean stew")
    fake_n8n.agent_answer = AgentAnswer(answer="Try the stew [1] or the soup [3].", recipe_ids=[stew, cake, soup])

    data = ask(client, ana, "something warm")

    assert data["answer"] == "Try the stew [1] or the soup [3]."
    assert titles(data) == ["Bean stew", "Carrot cake", "Pumpkin soup"]
    assert fake_n8n.questions == ["something warm"]


def test_sources_have_the_usual_recipe_shape_for_the_user(client, ana, fake_n8n):
    soup = create(client, ana, "Pumpkin soup")
    client.put(f"/api/recipes/{soup}/favorite", json={"is_favorite": True}, headers=ana)
    fake_n8n.agent_answer = AgentAnswer(answer="The soup [1].", recipe_ids=[soup])

    (recipe,) = ask(client, ana, "soup please")["sources"]

    assert recipe["id"] == soup
    assert recipe["is_mine"] is True
    assert recipe["is_favorite"] is True
    assert recipe["tags"] == []
    assert recipe["steps"]


def test_a_deleted_or_repeated_id_is_left_out(client, ana, fake_n8n):
    soup = create(client, ana, "Pumpkin soup")
    gone = create(client, ana, "Old stew")
    client.delete(f"/api/recipes/{gone}", headers=ana)
    fake_n8n.agent_answer = AgentAnswer(answer="Soup [1].", recipe_ids=[soup, gone, soup])

    assert titles(ask(client, ana, "soup please")) == ["Pumpkin soup"]


def test_no_match_gives_the_answer_and_no_sources(client, ana, fake_n8n):
    create(client, ana, "Pumpkin soup")
    fake_n8n.agent_answer = AgentAnswer(answer="I found no matching recipe.", recipe_ids=[])

    data = ask(client, ana, "how do I fix my car")

    assert data == {"answer": "I found no matching recipe.", "sources": []}


# --- n8n gives nothing usable: the keyword fallback --------------------------------


def test_a_failing_n8n_gives_no_answer_and_keyword_sources_best_first(client, ana, fake_n8n):
    create(client, ana, "Bean stew", ingredients="Beans\nCarrots")
    create(client, ana, "Carrot soup", ingredients="Carrots\nPumpkin")  # both words, one in the title
    create(client, ana, "Lemon tart", ingredients="Lemons")  # neither word
    fake_n8n.agent_answer = None

    data = ask(client, ana, "carrot soup")

    assert data["answer"] is None
    assert titles(data) == ["Carrot soup", "Bean stew"]


def test_the_fallback_matches_any_word_of_the_question(client, ana, fake_n8n):
    create(client, ana, "Pumpkin soup")
    create(client, ana, "Quinoa salad")
    fake_n8n.agent_answer = None

    data = ask(client, ana, "pumpkin or quinoa please")

    assert sorted(titles(data)) == ["Pumpkin soup", "Quinoa salad"]


def test_the_fallback_gives_at_most_five(client, ana, fake_n8n):
    for n in range(7):
        create(client, ana, f"Rice bowl {n}")
    fake_n8n.agent_answer = None

    assert len(ask(client, ana, "rice")["sources"]) == 5


def test_the_fallback_with_no_word_in_common_is_empty(client, ana, fake_n8n):
    create(client, ana, "Pumpkin soup")
    fake_n8n.agent_answer = None

    assert ask(client, ana, "what can I") == {"answer": None, "sources": []}


def test_without_an_n8n_url_the_real_client_falls_back(client, ana, monkeypatch):
    """The real client, with N8N_URL empty, makes no request and gives the fallback.

    The fake_n8n fixture removes this override again after the test.
    """
    monkeypatch.setattr(get_settings(), "n8n_url", "")
    app.dependency_overrides[get_n8n] = lambda: N8nClient()
    create(client, ana, "Pumpkin soup")

    assert titles(ask(client, ana, "pumpkin")) == ["Pumpkin soup"]


# --- Refused requests ------------------------------------------------------------


def test_asking_needs_a_login(client, fake_n8n):
    response = client.post(URL, json={"question": "soup please"})

    assert response.status_code == 401
    assert fake_n8n.questions == []


@pytest.mark.parametrize("question", ["ab", "   a  ", "x" * 301, ""], ids=["2", "blank", "301", "empty"])
def test_a_question_outside_3_to_300_characters_is_refused(client, ana, fake_n8n, question):
    response = client.post(URL, json={"question": question}, headers=ana)

    assert response.status_code == 422
    assert fake_n8n.questions == []


def test_a_question_is_trimmed_before_it_is_asked(client, ana, fake_n8n):
    fake_n8n.agent_answer = AgentAnswer(answer="None.", recipe_ids=[])

    ask(client, ana, "   soup please  ")

    assert fake_n8n.questions == ["soup please"]
