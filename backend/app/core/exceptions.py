"""Global exception handling.

Rules: never leak tracebacks or internals to clients, always return a
consistent ``{"detail": ...}`` body, and always log the server side.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import get_logger

logger = get_logger("exceptions")


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    logger.warning("validation error on %s %s: %s", request.method, request.url.path, exc.errors())
    # NOTE (Stage 2 fix): exc.errors() embeds the raw ValueError raised
    # by custom validators in each error's "ctx" — not JSON-serialisable,
    # so the handler itself crashed with a 500/TypeError the first time
    # a custom validator fired. Drop "ctx" (FastAPI's
    # RequestValidationError.errors() takes no keyword arguments, so
    # the pydantic include_context flag cannot be used here); the
    # encoder normalises the rest (e.g. loc tuples).
    errors = jsonable_encoder(
        [{k: v for k, v in err.items() if k != "ctx"} for err in exc.errors()]
    )
    return JSONResponse(
        status_code=422,
        content={"detail": "Validation failed", "errors": errors},
    )


async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    # NOTE (Stage 2 fix): the Stage 1 handler dropped exc.headers, so
    # headers set by the raising code (e.g. the login rate limiter's
    # Retry-After) never reached the client. Forward them.
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=dict(exc.headers) if exc.headers else None,
    )


async def unhandled_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    logger.exception("unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
