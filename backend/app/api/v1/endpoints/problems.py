"""Problem endpoints — public list + detail. No auth required."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.problem import ProblemDetail, ProblemListResponse
from app.services import problem_service

router = APIRouter(prefix="/problems", tags=["problems"])


@router.get("", response_model=ProblemListResponse)
def list_problems(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=50),
    difficulty: str | None = Query(default=None),
    topic: str | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str = Query(default="title"),
    sort_order: str = Query(default="asc"),
    db: Session = Depends(get_db),
) -> ProblemListResponse:
    if sort_by not in problem_service.VALID_SORT_BY:
        raise HTTPException(
            status_code=422,
            detail="sort_by must be one of: title, difficulty, created_at",
        )
    if sort_order not in problem_service.VALID_SORT_ORDER:
        raise HTTPException(
            status_code=422, detail="sort_order must be one of: asc, desc"
        )
    return problem_service.list_problems(
        db,
        page=page,
        page_size=page_size,
        difficulty=difficulty,
        topic=topic,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get("/{slug}", response_model=ProblemDetail)
def get_problem(
    slug: str, db: Session = Depends(get_db)
) -> ProblemDetail:
    return problem_service.get_problem_detail(db, slug)
