import pytest

from app.main import app
from app.routers.embeddings import loaded_model
from app.services import embeddings
from tests.test_import import key_header

URL = "/api/embeddings"


class FakeModel:
    """Stands in for the real model: records what it gets, returns a vector per text.

    Each vector starts with the text's length, so a test can tell which vector
    belongs to which text, and has the real model's 768 numbers.
    """

    def __init__(self):
        self.calls: list[list[str]] = []

    def embed(self, texts):
        self.calls.append(list(texts))
        return [[float(len(text))] + [0.0] * (embeddings.DIMENSIONS - 1) for text in texts]


@pytest.fixture
def fake_model(client):
    model = FakeModel()
    app.dependency_overrides[loaded_model] = lambda: model
    yield model
    app.dependency_overrides.pop(loaded_model, None)


def test_documents_get_the_document_prefix(client, fake_model):
    response = client.post(
        URL, json={"texts": ["Pancakes", "Lentil soup"], "kind": "document"}, headers=key_header()
    )

    assert response.status_code == 200
    assert fake_model.calls == [["search_document: Pancakes", "search_document: Lentil soup"]]


def test_questions_get_the_query_prefix(client, fake_model):
    response = client.post(
        URL, json={"texts": ["What has eggs?"], "kind": "query"}, headers=key_header()
    )

    assert response.status_code == 200
    assert fake_model.calls == [["search_query: What has eggs?"]]


def test_vectors_come_back_in_the_order_of_the_texts(client, fake_model):
    texts = ["a", "abcd", "ab"]
    response = client.post(URL, json={"texts": texts, "kind": "document"}, headers=key_header())

    vectors = response.json()["embeddings"]
    assert len(vectors) == 3
    assert all(len(vector) == 768 for vector in vectors)
    prefix = len("search_document: ")
    assert [vector[0] for vector in vectors] == [prefix + 1, prefix + 4, prefix + 2]


@pytest.mark.parametrize(
    "body",
    [
        {"texts": [], "kind": "document"},
        {"texts": ["x"] * 17, "kind": "document"},
        {"texts": [""], "kind": "document"},
        {"texts": ["x" * 8001], "kind": "document"},
        {"texts": ["x"], "kind": "passage"},
        {"texts": ["x"]},
    ],
    ids=["no texts", "17 texts", "empty text", "8001 characters", "unknown kind", "no kind"],
)
def test_a_bad_body_is_refused(client, fake_model, body):
    response = client.post(URL, json=body, headers=key_header())

    assert response.status_code == 422
    assert fake_model.calls == []


def test_the_limits_themselves_are_allowed(client, fake_model):
    body = {"texts": ["x" * 8000] * 16, "kind": "document"}
    response = client.post(URL, json=body, headers=key_header())

    assert response.status_code == 200
    assert len(response.json()["embeddings"]) == 16


@pytest.mark.parametrize("headers", [{}, {"X-API-Key": "wrong-key"}], ids=["missing", "wrong"])
def test_without_the_right_key_the_model_is_not_used(client, fake_model, headers):
    response = client.post(URL, json={"texts": ["x"], "kind": "query"}, headers=headers)

    assert response.status_code == 401
    assert fake_model.calls == []


def test_a_missing_model_gives_503_and_is_not_downloaded(client, monkeypatch, tmp_path):
    # The real loader, pointed at an empty folder: it must refuse, not download.
    monkeypatch.setattr(embeddings, "MODEL_DIR", tmp_path)
    monkeypatch.setattr(embeddings, "_embedder", None)

    response = client.post(URL, json={"texts": ["x"], "kind": "query"}, headers=key_header())

    assert response.status_code == 503
    assert "python -m scripts.download_model" in response.json()["detail"]
    assert list(tmp_path.iterdir()) == []
    assert embeddings._embedder is None
