"""The backend's calls to n8n.

After a recipe is saved, the backend pokes n8n's "Embed recipes" workflow, which
gives the recipe its new vector (8.2). n8n may be stopped or asleep: then the
recipe is saved anyway, and the workflow's hourly run catches up.
"""

import logging

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 5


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


_client = N8nClient()


def get_n8n() -> N8nClient:
    """The FastAPI dependency. Tests replace it with a fake."""
    return _client
