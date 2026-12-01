"""Model package — importing this package registers every model with
``Base.metadata`` so Alembic autogenerate sees them all.
"""

from __future__ import annotations

from app.models.problem import Difficulty, Problem  # noqa: F401
from app.models.test_case import TestCase  # noqa: F401
from app.models.topic import Topic, problem_topics  # noqa: F401
from app.models.user import User  # noqa: F401

__all__ = [
    "Difficulty",
    "Problem",
    "TestCase",
    "Topic",
    "User",
    "problem_topics",
]
