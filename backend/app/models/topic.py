"""Topic model + the Problem <-> Topic many-to-many table.

Topics are a fixed seed list in Stage 2 ("Arrays", "Strings", ...),
not free text. The association table uses a composite primary key
and cascades on both sides so deleting a problem or a topic removes
only the link rows.
"""

from __future__ import annotations

import uuid

from sqlalchemy import Column, ForeignKey, String, Table, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

# Association table: problem_topics(problem_id, topic_id).
# Composite PK; the index on topic_id lets "problems by topic"
# queries run without scanning the whole table.
problem_topics = Table(
    "problem_topics",
    Base.metadata,
    Column(
        "problem_id",
        Uuid,
        ForeignKey("problems.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "topic_id",
        Uuid,
        ForeignKey("topics.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    ),
)


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )

    problems: Mapped[list["Problem"]] = relationship(
        "Problem",
        secondary=problem_topics,
        back_populates="topics",
        lazy="selectin",
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Topic name={self.name!r}>"
