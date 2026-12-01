"""Health endpoint — the only endpoint in Stage 1."""

from __future__ import annotations

from fastapi import APIRouter

from app import __version__
from app.core.config import get_settings
from app.db.session import check_database
from app.schemas.health import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        service="bytevanta-api",
        version=__version__,
        database=check_database(),  # type: ignore[arg-type]
        environment=settings.environment,
    )
