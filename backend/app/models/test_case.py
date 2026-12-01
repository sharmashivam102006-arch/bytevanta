"""TestCase model.

A case is either a SAMPLE (``is_sample=True, is_hidden=False`` —
mirrored into ``Problem.examples`` JSON and shown on the problem
page) or a HIDDEN case (``is_sample=False, is_hidden=True`` — used
only by the judge in Stage 3, never returned by the public API).
``order_index`` gives a deterministic run order.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class TestCase(Base):
    __tablename__ = "test_cases"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    problem_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("problems.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    input_data: Mapped[str] = mapped_column(Text, nullable=False)
    expected_output: Mapped[str] = mapped_column(Text, nullable=False)
    is_sample: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    is_hidden: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )
    order_index: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    problem: Mapped["Problem"] = relationship(
        "Problem", back_populates="test_cases"
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return (
            f"<TestCase problem_id={self.problem_id} "
            f"sample={self.is_sample} hidden={self.is_hidden} "
            f"order={self.order_index}>"
        )
