"""FastAPI entry point, CORS setup, and startup lifecycle."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import (
    get_ats_rules_config,
    get_env_settings,
    get_weights_config,
)
from app.matching.semantic import preload_embedder


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Validate YAML configs on startup and optionally preload the embedding model."""
    get_env_settings()
    get_weights_config()
    get_ats_rules_config()
    if os.getenv("PRELOAD_EMBEDDING_MODEL", "").strip().lower() in {"1", "true", "yes"}:
        preload_embedder()
    yield


def create_app() -> FastAPI:
    env = get_env_settings()
    app = FastAPI(
        title="ATS Resume Analyzer API",
        version="0.1.0",
        description=(
            "Explainable NLP and rule-based ATS resume scoring pipeline. "
            "Files are processed in memory and discarded immediately."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=env.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(router)
    return app


app = create_app()
