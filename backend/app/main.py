"""BYTEVANTA backend entry point."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.v1.router import api_router
from app.api.v1.endpoints.health import get_health as root_health
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger

logger = get_logger("main")


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()

    app = FastAPI(
        title="BYTEVANTA API",
        description=(
            "Online coding and algorithm practice platform — "
            "automated judging. Stage 1: foundation only."
        ),
        version=__version__,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    # Canonical health check, plus the versioned copy.
    app.add_api_route("/health", root_health, methods=["GET"], tags=["health"])
    app.include_router(api_router, prefix="/api/v1")

    logger.info(
        "bytevanta api starting (environment=%s)", settings.environment
    )
    return app


app = create_app()
