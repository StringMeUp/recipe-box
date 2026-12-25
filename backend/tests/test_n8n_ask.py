"""The n8n client's ask() (8.4), through a fake transport: nothing leaves the machine."""

import json
import logging

import httpx
import pytest

from app.config import get_settings
from app.services.n8n import ASK_TIMEOUT_SECONDS, AgentAnswer, N8nClient


@pytest.fixture
def n8n_settings(monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "n8n_url", "http://n8n.test:5678/")
    monkeypatch.setattr(settings, "ask_webhook_secret", "test-ask-secret")
    return settings


def client_answering(handler):
    """A client whose requests go to handler instead of the network, and the list of them."""
    requests = []

    def record(request):
        requests.append(request)
        return handler(request)

    return N8nClient(httpx.Client(transport=httpx.MockTransport(record))), requests


def test_ask_sends_the_question_with_the_secret_and_returns_the_answer(n8n_settings):
    client, requests = client_answering(
        lambda request: httpx.Response(200, json={"answer": "Try the soup [1].", "recipe_ids": [7, 3]})
    )

    result = client.ask("something warm")

    assert result == AgentAnswer(answer="Try the soup [1].", recipe_ids=[7, 3])
    (request,) = requests
    assert request.method == "POST"
    assert str(request.url) == "http://n8n.test:5678/webhook/ask"
    assert request.headers["X-Webhook-Secret"] == "test-ask-secret"
    assert json.loads(request.content) == {"question": "something warm"}
    assert request.extensions["timeout"]["read"] == ASK_TIMEOUT_SECONDS


def test_ask_does_nothing_without_an_n8n_url(n8n_settings, monkeypatch):
    monkeypatch.setattr(n8n_settings, "n8n_url", "")
    client, requests = client_answering(lambda request: httpx.Response(200))

    assert client.ask("soup") is None
    assert requests == []


def refuse_connection(request):
    raise httpx.ConnectError("Connection refused", request=request)


def time_out(request):
    raise httpx.ReadTimeout("timed out", request=request)


@pytest.mark.parametrize(
    "handler",
    [
        refuse_connection,
        time_out,
        lambda request: httpx.Response(500, json={"message": "Error in workflow"}),
        lambda request: httpx.Response(403, json={"detail": "Wrong or missing X-Webhook-Secret"}),
        lambda request: httpx.Response(200, text="<html>n8n is starting</html>"),
        lambda request: httpx.Response(200, json={"answer": "Hi"}),
        lambda request: httpx.Response(200, json={"answer": "", "recipe_ids": []}),
        lambda request: httpx.Response(200, json={"answer": None, "recipe_ids": []}),
        lambda request: httpx.Response(200, json={"answer": "Hi", "recipe_ids": ["7"]}),
        lambda request: httpx.Response(200, json={"answer": "Hi", "recipe_ids": 7}),
        lambda request: httpx.Response(200, json=[{"answer": "Hi", "recipe_ids": []}]),
    ],
    ids=[
        "connection refused", "timeout", "500", "403", "not json", "no recipe_ids",
        "empty answer", "null answer", "id as text", "ids not a list", "a list",
    ],
)
def test_a_failing_or_strange_answer_gives_none_and_a_warning(n8n_settings, caplog, handler):
    client, _ = client_answering(handler)

    with caplog.at_level(logging.WARNING, logger="app.services.n8n"):
        assert client.ask("soup") is None
    assert "Ask agent at http://n8n.test:5678/webhook/ask gave no usable answer" in caplog.text
