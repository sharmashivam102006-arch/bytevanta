"""Versioned API router.

Every Stage 2+ resource router (auth, problems, submissions, ...)
registers here under ``/api/v1``. Stage 1 registers only health.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.endpoints import auth, health, problems

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router)
api_router.include_router(problems.router)
