"""Problem service — list/detail logic, thin-route friendly."""

from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.problem import Difficulty, Problem
from app.repositories import problem_repository
from app.schemas.problem import (
    Example,
    ProblemDetail,
    ProblemListResponse,
    ProblemSummary,
)

VALID_SORT_BY = {"title", "difficulty", "created_at"}
VALID_SORT_ORDER = {"asc", "desc"}


def _to_summary(problem: Problem) -> ProblemSummary:
    return ProblemSummary(
        id=problem.id,
        slug=problem.slug,
        title=problem.title,
        difficulty=problem.difficulty,
        topics=[topic.name for topic in problem.topics],
        time_limit_ms=problem.time_limit_ms,
        memory_limit_mb=problem.memory_limit_mb,
        created_at=problem.created_at,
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
) -> ProblemListResponse:
    normalised_difficulty: str | None = None
    if difficulty is not None:
        try:
            normalised_difficulty = Difficulty.normalise(difficulty).value
        except ValueError:
            raise HTTPException(
                status_code=422,
                detail=f"difficulty must be one of: Easy, Medium, Hard",
            )

    items, total = problem_repository.list_problems(
        db,
        page=page,
        page_size=page_size,
        difficulty=normalised_difficulty,
        topic=topic,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    total_pages = (total + page_size - 1) // page_size if total else 0
    return ProblemListResponse(
        items=[_to_summary(p) for p in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


def get_problem_detail(db: Session, slug: str) -> ProblemDetail:
    """Published-only detail. Hidden test cases are never queried on
    this path — ``examples`` come from the problem's JSON column."""
    problem = problem_repository.get_by_slug(db, slug)
    if problem is None or not problem.is_published:
        raise HTTPException(status_code=404, detail="Problem not found")
    return ProblemDetail(
        id=problem.id,
        slug=problem.slug,
        title=problem.title,
        description=problem.description,
        difficulty=problem.difficulty,
        topics=[topic.name for topic in problem.topics],
        constraints=problem.constraints,
        input_format=problem.input_format,
        output_format=problem.output_format,
        examples=[
            Example.model_validate(e) for e in (problem.examples or [])
        ],
        hints=problem.hints,
        time_limit_ms=problem.time_limit_ms,
        memory_limit_mb=problem.memory_limit_mb,
        is_published=problem.is_published,
        created_at=problem.created_at,
        updated_at=problem.updated_at,
    )
