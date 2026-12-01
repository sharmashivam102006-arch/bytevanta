"""Problem repository — all Problem/Topic queries live here.

List filtering and pagination happen at the DB level (``LIMIT`` /
``OFFSET``), never by loading every problem into Python.
"""

from __future__ import annotations

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, selectinload

from app.models.problem import Difficulty, Problem
from app.models.topic import Topic


def get_by_slug(db: Session, slug: str) -> Problem | None:
    """Detail lookup; topics are selectin-loaded, test cases are NOT
    queried on this path at all (hidden-test protection)."""
    return db.scalar(
        select(Problem)
        .options(selectinload(Problem.topics))
        .where(Problem.slug == slug)
    )


_DIFFICULTY_ORDER = case(
    (Problem.difficulty == Difficulty.EASY.value, 0),
    (Problem.difficulty == Difficulty.MEDIUM.value, 1),
    (Problem.difficulty == Difficulty.HARD.value, 2),
    else_=3,
)


def list_problems(
    db: Session,
    *,
    page: int,
    page_size: int,
    difficulty: str | None,
    topic: str | None,
    search: str | None,
    sort_by: str,
    sort_order: str,
) -> tuple[list[Problem], int]:
    """Published-only list. Returns ``(items, total)``."""
    stmt = (
        select(Problem)
        .options(selectinload(Problem.topics))
        .where(Problem.is_published.is_(True))
    )
    count_stmt = (
        select(func.count())
        .select_from(Problem)
        .where(Problem.is_published.is_(True))
    )

    if difficulty is not None:
        stmt = stmt.where(Problem.difficulty == difficulty)
        count_stmt = count_stmt.where(Problem.difficulty == difficulty)

    if topic is not None:
        # Topic matches by slug OR name, case-insensitively.
        topic_filter = (
            select(Problem.id)
            .join(Problem.topics)
            .where(
                (func.lower(Topic.slug) == topic.lower())
                | (func.lower(Topic.name) == topic.lower())
            )
        )
        stmt = stmt.where(Problem.id.in_(topic_filter))
        count_stmt = count_stmt.where(Problem.id.in_(topic_filter))

    if search is not None:
        # ilike() works on PostgreSQL (ILIKE) and SQLite (LIKE).
        stmt = stmt.where(Problem.title.ilike(f"%{search}%"))
        count_stmt = count_stmt.where(Problem.title.ilike(f"%{search}%"))

    if sort_by == "difficulty":
        order_col = _DIFFICULTY_ORDER
    elif sort_by == "created_at":
        order_col = Problem.created_at
    else:  # "title"
        order_col = Problem.title
    if sort_order == "desc":
        order_col = order_col.desc()
    else:
        order_col = order_col.asc()
    # Deterministic tie-break so pagination is stable.
    stmt = stmt.order_by(order_col, Problem.slug.asc())

    total = db.scalar(count_stmt) or 0
    items = list(
        db.scalars(
            stmt.offset((page - 1) * page_size).limit(page_size)
        ).all()
    )
    return items, total
