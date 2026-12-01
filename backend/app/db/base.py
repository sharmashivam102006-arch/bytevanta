"""SQLAlchemy 2.0 declarative base.

Stage 1 has no models — the first models (users, problems, ...) arrive
in Stage 2 and will import this base. Alembic's ``env.py`` imports it
so ``target_metadata`` is ready when models exist.
"""

from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
