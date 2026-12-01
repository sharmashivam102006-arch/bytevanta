"""Problem model.

Difficulty decision (recorded here and in docs/DATABASE_DESIGN.md):
the column is a plain ``VARCHAR(10)`` with a ``CHECK`` constraint
over ``('Easy', 'Medium', 'Hard')``, and ``Difficulty`` is a Python
``str`` enum used by the schemas/services. A native PostgreSQL enum
was deliberately NOT used: it would need a custom type in the
migration and breaks the SQLite test database, while a CHECK gives
the same guarantee on both backends. The stored values are the
title-cased words "Easy"/"Medium"/"Hard" (the API accepts them
case-insensitively and normalises to these).

``examples`` is a JSON list of ``{input, output, explanation?}`` —
these are the SAMPLE cases shown on the problem page. Hidden test
cases live only in the ``test_cases`` table and are never returned
by the public API.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    JSON,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.topic import problem_topics


class Difficulty(str, enum.Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"

    @classmethod
    def normalise(cls, value: str) -> "Difficulty":
        """Case-insensitive parse; raises ValueError on unknown input."""
        for member in cls:
            if member.value.lower() == value.strip().lower():
                return member
        raise ValueError(f"Unknown difficulty: {value!r}")


class Problem(Base):
    __tablename__ = "problems"
    __table_args__ = (
        CheckConstraint(
            "difficulty IN ('Easy', 'Medium', 'Hard')",
            name="ck_problems_difficulty",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(10), nullable=False)
    constraints: Mapped[str | None] = mapped_column(Text, nullable=True)
    input_format: Mapped[str | None] = mapped_column(Text, nullable=True)
    output_format: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Sample cases shown on the problem page. sa.JSON -> JSONB on
    # PostgreSQL, TEXT on SQLite; same migration applies to both.
    examples: Mapped[list] = mapped_column(
        JSON, nullable=False, default=list
    )
    hints: Mapped[list | None] = mapped_column(JSON, nullable=True)
    time_limit_ms: Mapped[int] = mapped_column(
        Integer, default=2000, nullable=False
    )
    memory_limit_mb: Mapped[int] = mapped_column(
        Integer, default=256, nullable=False
    )
    is_published: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    topics: Mapped[list["Topic"]] = relationship(
        "Topic",
        secondary=problem_topics,
        back_populates="problems",
        lazy="selectin",
    )
    test_cases: Mapped[list["TestCase"]] = relationship(
        "TestCase",
        back_populates="problem",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="TestCase.order_index",
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Problem slug={self.slug!r} difficulty={self.difficulty!r}>"
