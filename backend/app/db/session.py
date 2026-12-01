"""Database engine and session factory.

The engine is created lazily and only when ``DATABASE_URL`` is set.
Stage 1 deliberately ships without a configured database: there are
no models yet, and ``/health`` reports ``database: "not-configured"``
instead of pretending a database exists.
"""

from __future__ import annotations

from functools import lru_cache

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("db")


@lru_cache
def get_engine() -> Engine | None:
    settings = get_settings()
    if not settings.database_url:
        return None
    url = settings.database_url
    if url.startswith("postgresql"):
        # Production path. NOTE (Stage 2 fix): Stage 1 passed
        # ``pool_precheck=True`` here, but that argument does not exist
        # in SQLAlchemy 2.0 / psycopg3 — the engine failed to create
        # the moment a real DATABASE_URL was set (Stage 1 never had
        # one, so the bug was latent). The 2.0 equivalent is
        # ``pool_pre_ping``.
        engine = create_engine(url, pool_pre_ping=True)
    else:
        # SQLite (isolated test/dev database only — never production).
        # pool_precheck is a PostgreSQL-dialect argument and SQLite
        # rejects it; check_same_thread=False lets the TestClient
        # portal thread use the file-backed connection.
        engine = create_engine(
            url, connect_args={"check_same_thread": False}
        )
    return engine


def get_session_factory() -> sessionmaker[Session] | None:
    engine = get_engine()
    if engine is None:
        return None
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    """FastAPI dependency. 503s while no database is configured."""
    factory = get_session_factory()
    if factory is None:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=503, detail="Database is not configured yet"
        )
    with factory() as session:
        yield session


def check_database() -> str:
    """One-word database status for /health: ok | error | not-configured."""
    engine = get_engine()
    if engine is None:
        return "not-configured"
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return "ok"
    except Exception:
        logger.exception("database health check failed")
        return "error"
