"""Seed runner — ``python -m app.db.seed`` from ``backend/``.

Idempotent: problems upsert by slug, topics upsert by slug, and a
problem's test cases are deleted and recreated on every run, so
running the seed twice creates zero duplicates and re-seeding after
editing ``seed_data.py`` picks up the new cases.

Run ONLY after migrations succeed (``alembic upgrade head``). This
script never creates tables — if they do not exist it fails with a
clear message instead of silently building a schema Alembic does
not know about.

No users are seeded.
"""

from __future__ import annotations

import sys

from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.db.seed_data import PROBLEMS
from app.db.session import get_session_factory
from app.models.problem import Problem
from app.models.test_case import TestCase
from app.models.topic import Topic

logger = get_logger("seed")


def _slugify(name: str) -> str:
    return name.strip().lower().replace(" ", "-")


def _get_or_create_topic(db: Session, name: str) -> Topic:
    slug = _slugify(name)
    topic = db.scalar(select(Topic).where(Topic.slug == slug))
    if topic is None:
        topic = Topic(name=name, slug=slug)
        db.add(topic)
        db.flush()
    return topic


def seed(db: Session) -> dict[str, int]:
    """Upsert all seed problems. Returns counts for the report."""
    counts = {"problems": 0, "topics": 0, "test_cases": 0}
    for data in PROBLEMS:
        topic_objs = [_get_or_create_topic(db, name) for name in data["topics"]]

        problem = db.scalar(
            select(Problem).where(Problem.slug == data["slug"])
        )
        if problem is None:
            problem = Problem(slug=data["slug"])
            db.add(problem)
        problem.title = data["title"]
        problem.description = data["description"]
        problem.difficulty = data["difficulty"]
        problem.constraints = data["constraints"]
        problem.input_format = data["input_format"]
        problem.output_format = data["output_format"]
        problem.examples = data["examples"]
        problem.hints = data["hints"]
        problem.time_limit_ms = data["time_limit_ms"]
        problem.memory_limit_mb = data["memory_limit_mb"]
        problem.is_published = data["is_published"]
        problem.topics = topic_objs
        db.flush()

        # Delete-and-recreate: test cases have no stable natural key
        # worth upserting on, and this guarantees a re-seed exactly
        # replaces the old case set (no stale cases survive an edit).
        # NOTE: delete by QUERY on problem_id, not by walking
        # problem.test_cases — the in-memory relationship collection
        # can be stale (cases are added via db.add with a FK, which
        # does not update the cached collection), so a traversal-based
        # delete silently skipped cases on re-seed (found 2026-12-01:
        # second seed grew the table from 129 to 208 rows).
        db.execute(delete(TestCase).where(TestCase.problem_id == problem.id))
        db.expire(problem, ["test_cases"])
        db.flush()
        for case in data["test_cases"]:
            db.add(
                TestCase(
                    problem_id=problem.id,
                    input_data=case["input"],
                    expected_output=case["expected"],
                    is_sample=case["is_sample"],
                    is_hidden=case["is_hidden"],
                    order_index=case["order"],
                )
            )
        counts["problems"] += 1
        counts["test_cases"] += len(data["test_cases"])

    db.commit()
    counts["topics"] = len(db.scalars(select(Topic)).all())
    return counts


def main() -> int:
    factory = get_session_factory()
    if factory is None:
        print(
            "DATABASE_URL is not set — copy backend/.env.example to .env "
            "and set a real PostgreSQL URL, then run "
            "'alembic upgrade head' before seeding.",
            file=sys.stderr,
        )
        return 2
    try:
        with factory() as db:
            # Fail clearly if migrations have not run yet.
            db.execute(select(Problem.id).limit(1))
            counts = seed(db)
    except SQLAlchemyError as exc:
        print(
            "Seeding failed — have migrations run? "
            "Run 'alembic upgrade head' first. "
            f"Underlying error: {exc}",
            file=sys.stderr,
        )
        return 1
    print(
        f"Seeded {counts['problems']} problems, "
        f"{counts['topics']} topics, "
        f"{counts['test_cases']} test cases."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
