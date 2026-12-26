from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import mcp_server
from app.config import get_settings
from app.routers import ask, auth, embeddings, health, recipes, tags


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Runs while the API runs: starts the MCP session manager behind /mcp (step 9.6)."""
    async with mcp_server.http_session():
        yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(recipes.router, prefix="/api")
app.include_router(tags.router, prefix="/api")
app.include_router(embeddings.router, prefix="/api")
app.include_router(ask.router, prefix="/api")

# The MCP tools over streamable HTTP (step 9.6), calling this same app in process.
mcp_server.use_app(app)
app.router.add_route("/mcp", mcp_server.http_endpoint, methods=["GET", "POST", "DELETE"], include_in_schema=False)
