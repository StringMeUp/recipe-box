"""The backend's calls to n8n.

After a recipe is saved, the backend pokes n8n's "Embed recipes" workflow, which
gives the recipe its new vector (8.2). n8n may be stopped or asleep: then the
recipe is saved anyway, and the workflow's hourly run catches up.

For "Ask" (8.4), the backend asks the "Ask agent" workflow and waits for its
answer. Any failure gives None, and the caller falls back to a keyword search.
"""

import logging

import httpx
from pydantic import BaseModel, Field, StrictInt, ValidationError

from app.config import get_settings

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 5
ASK_TIMEOUT_SECONDS = 30


class AgentAnswer(BaseModel):
    """What "Ask agent" answers. Anything else counts as a failure.

    Strict types: "7" is not an id and 7 is not an answer, so a wrong type is
    refused instead of quietly converted (Pydantic converts by default).
    """

    answer: str = Field(min_length=1, strict=True)
    recipe_ids: list[StrictInt]


class N8nClient:
    def __init__(self, http: httpx.Client | None = None) -> None:
        # Tests pass a client with a fake transport, so nothing leaves the machine.
        self._http = http or httpx.Client()

    def start_embedding(self) -> None:
        """Starts "Embed recipes". Never raises: a failure is logged and ignored."""
        settings = get_settings()
        if not settings.n8n_url:
            return
        url = settings.n8n_url.rstrip("/") + "/webhook/embed-recipes"
        try:
            response = self._http.post(
                url,
                headers={"X-Webhook-Secret": settings.embed_webhook_secret},
                timeout=TIMEOUT_SECONDS,
            )
            response.raise_for_status()
        except httpx.HTTPError as error:
            logger.warning("Could not start Embed recipes at %s: %s", url, error)

    def ask(self, question: str) -> AgentAnswer | None:
        """Asks "Ask agent". None when n8n is off, down, slow or answers another shape."""
        settings = get_settings()
        if not settings.n8n_url:
            return None
        url = settings.n8n_url.rstrip("/") + "/webhook/ask"
        try:
            response = self._http.post(
                url,
                headers={"X-Webhook-Secret": settings.ask_webhook_secret},
                json={"question": question},
                timeout=ASK_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            return AgentAnswer.model_validate(response.json())
        except (httpx.HTTPError, ValueError, ValidationError) as error:
            # ValueError: the body isn't JSON. ValidationError: JSON of the wrong shape.
            logger.warning("Ask agent at %s gave no usable answer: %s", url, error)
            return None


_client = N8nClient()


def get_n8n() -> N8nClient:
    """The FastAPI dependency. Tests replace it with a fake."""
    return _client
