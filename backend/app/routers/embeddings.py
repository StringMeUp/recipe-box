from fastapi import APIRouter, Depends, HTTPException, status

from app.schemas.embedding import EmbeddingsIn, EmbeddingsOut
from app.services import embeddings
from app.services.auth import require_ingest_key

router = APIRouter(prefix="/embeddings", tags=["embeddings"])


def loaded_model() -> embeddings.Embedder:
    """The model as a dependency, so tests can swap in a fake. 503 if it isn't downloaded."""
    try:
        return embeddings.get_embedder()
    except embeddings.ModelNotDownloadedError as error:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(error)) from None


# The key check is listed in the decorator, so FastAPI runs it before loaded_model:
# a caller without the key never loads the model.
@router.post("", response_model=EmbeddingsOut, dependencies=[Depends(require_ingest_key)])
def create_embeddings(
    body: EmbeddingsIn, model: embeddings.Embedder = Depends(loaded_model)
) -> EmbeddingsOut:
    # A plain def, so FastAPI runs it in a worker thread while the model computes.
    return EmbeddingsOut(embeddings=embeddings.embed_texts(model, body.texts, body.kind))
