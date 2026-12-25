"""Turns texts into vectors with nomic-embed-text v1.5, run by fastembed.

Only n8n calls this, through POST /api/embeddings: it stores recipe vectors (8.2)
and embeds questions (8.3).
"""

import threading
from pathlib import Path
from typing import Literal, Protocol

MODEL_NAME = "nomic-ai/nomic-embed-text-v1.5-Q"
DIMENSIONS = 768
# Inside the project, so Render keeps it from the build to the start (9.1). Gitignored.
MODEL_DIR = Path(__file__).resolve().parents[2] / ".models"

Kind = Literal["document", "query"]

# Nomic was trained with a task word before every text, and fastembed doesn't add
# it for this model. Stored recipes are documents; questions are queries.
PREFIXES: dict[Kind, str] = {
    "document": "search_document: ",
    "query": "search_query: ",
}


class ModelNotDownloadedError(Exception):
    """The model isn't in MODEL_DIR. It's never downloaded while answering a request."""


class Embedder(Protocol):
    """What the endpoint needs from a model. Tests pass a fake with the same method."""

    def embed(self, texts: list[str]) -> list[list[float]]: ...


class FastEmbedder:
    """The real model. Loading it takes a few seconds and about 130 MB of files."""

    def __init__(self) -> None:
        # Imported here, so importing the app (and every test) doesn't load onnxruntime.
        from fastembed import TextEmbedding

        try:
            self._model = TextEmbedding(
                MODEL_NAME,
                cache_dir=str(MODEL_DIR),
                local_files_only=True,
                # Settings that keep the peak memory low enough for Render's 512 MB
                # (memory check, 8.1): one thread, no memory pool kept by onnxruntime
                # between calls, and at most 512 padded tokens computed at once.
                threads=1,
                enable_cpu_mem_arena=False,
                max_batch_tokens=512,
            )
        except Exception as error:
            raise ModelNotDownloadedError(
                "The embedding model isn't downloaded. "
                "Run `python -m scripts.download_model` in backend/."
            ) from error

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [vector.tolist() for vector in self._model.embed(texts)]


_embedder: Embedder | None = None
_lock = threading.Lock()


def get_embedder() -> Embedder:
    """The FastAPI dependency: loads the model on the first call and keeps it.

    The lock makes two first calls at once load it only once. A failed load is
    not kept, so the next call tries again after the model is downloaded.
    """
    global _embedder
    if _embedder is None:
        with _lock:
            if _embedder is None:
                _embedder = FastEmbedder()
    return _embedder


def embed_texts(embedder: Embedder, texts: list[str], kind: Kind) -> list[list[float]]:
    """One vector per text, in the same order, each with Nomic's prefix for its kind."""
    prefix = PREFIXES[kind]
    return embedder.embed([prefix + text for text in texts])


def download_model() -> None:
    """Downloads the model into MODEL_DIR. Run at build time, never by the API."""
    from fastembed import TextEmbedding

    TextEmbedding(MODEL_NAME, cache_dir=str(MODEL_DIR))
