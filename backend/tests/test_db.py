"""Database tests: unique constraints, CHECK constraint,
relationships, seed idempotency, and the Alembic migration
round-trip (on an isolated throwaway database)."""

from __future__ import annotations

import os
import tempfile

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.seed import seed
from app.models.problem import Problem
from app.models.test_case import TestCase
from app.models.topic import Topic
from app.models.user import User


def _user(**overrides):
    data = {
        "username": "alice",
        "email": "alice@example.com",
        "password_hash": hash_password("some password here"),
    }
    data.update(overrides)
    return User(**data)


def test_unique_username_constraint(db_session: Session) -> None:
    db_session.add(_user())
    db_session.commit()
    db_session.add(_user(email="other@example.com"))
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_unique_email_constraint(db_session: Session) -> None:
    db_session.add(_user())
    db_session.commit()
    db_session.add(_user(username="bob"))
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_unique_problem_slug_constraint(db_session: Session) -> None:
    db_session.add(
        Problem(title="A", slug="dup-slug", description="d", difficulty="Easy", examples=[])
    )
    db_session.commit()
    db_session.add(
        Problem(title="B", slug="dup-slug", description="d", difficulty="Easy", examples=[])
    )
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_difficulty_check_constraint(db_session: Session) -> None:
    db_session.add(
        Problem(
            title="Bad",
            slug="bad-difficulty",
            description="d",
            difficulty="Impossible",
            examples=[],
        )
    )
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_problem_topics_and_test_cases_relationships(seeded) -> None:
    db = seeded
    problem = db.scalar(
        select(Problem).where(Problem.slug == "sum-of-two-indices")
    )
    assert problem is not None
    assert {t.name for t in problem.topics} == {"Arrays", "Hashing"}
    assert len(problem.test_cases) == 8
    samples = [c for c in problem.test_cases if c.is_sample]
    hidden = [c for c in problem.test_cases if c.is_hidden]
    assert len(samples) == 3
    assert len(hidden) == 5
    # order_index is the deterministic run order.
    assert [c.order_index for c in problem.test_cases] == list(range(8))


def test_deleting_problem_cascades_to_test_cases(seeded) -> None:
    db = seeded
    problem = db.scalar(
        select(Problem).where(Problem.slug == "climb-the-steps")
    )
    problem_id = problem.id
    db.delete(problem)
    db.commit()
    remaining = db.scalars(
        select(TestCase).where(TestCase.problem_id == problem_id)
    ).all()
    assert remaining == []


def test_seed_is_idempotent(seeded) -> None:
    db = seeded
    n_problems = len(db.scalars(select(Problem)).all())
    n_topics = len(db.scalars(select(Topic)).all())
    n_cases = len(db.scalars(select(TestCase)).all())
    assert (n_problems, n_topics, n_cases) == (20, 10, 129)

    seed(db)  # second run
    assert len(db.scalars(select(Problem)).all()) == 20
    assert len(db.scalars(select(Topic)).all()) == 10
    assert len(db.scalars(select(TestCase)).all()) == 129


def test_seed_difficulty_mix(seeded) -> None:
    db = seeded
    by_difficulty = {}
    for problem in db.scalars(select(Problem)).all():
        by_difficulty[problem.difficulty] = by_difficulty.get(problem.difficulty, 0) + 1
    assert by_difficulty == {"Easy": 7, "Medium": 8, "Hard": 5}


def _alembic_config() -> Config:
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return Config(os.path.join(here, "alembic.ini"))


@pytest.fixture
def _migration_db_url(monkeypatch):
    """Point DATABASE_URL at a throwaway SQLite file for this test.

    alembic/env.py always takes the URL from settings (which read the
    environment), so the test must swap the env var — and restore it
    afterwards so the shared test database is untouched.
    """
    from app.core.config import get_settings

    tmp = tempfile.mkdtemp(prefix="bytevanta_migration_")
    url = f"sqlite:///{tmp}/migration.db"
    original = os.environ.get("DATABASE_URL")
    monkeypatch.setenv("DATABASE_URL", url)
    get_settings.cache_clear()
    try:
        yield url
    finally:
        # Restore the env var BEFORE clearing the settings cache:
        # monkeypatch's own undo runs after this fixture's teardown,
        # so restoring manually is what makes the next get_settings()
        # read the real test DATABASE_URL again.
        if original is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = original
        get_settings.cache_clear()


def test_migration_round_trip_on_throwaway_db(_migration_db_url) -> None:
    """upgrade head -> current is head -> downgrade -1 -> upgrade head.

    Runs on a fresh temp SQLite file so it never touches the test
    database. The same migration file was also verified against real
    PostgreSQL 16 manually (see the Stage 2 report).
    """
    cfg = _alembic_config()

    from alembic.runtime.migration import MigrationContext
    from alembic.script import ScriptDirectory
    from sqlalchemy import create_engine as _create_engine

    engine = _create_engine(_migration_db_url)
    head = ScriptDirectory.from_config(cfg).get_current_head()

    def current_revision():
        with engine.connect() as conn:
            return MigrationContext.configure(conn).get_current_revision()

    command.upgrade(cfg, "head")
    assert current_revision() == head

    # Downgrade drops everything; re-upgrade restores head.
    command.downgrade(cfg, "-1")
    assert current_revision() is None
    command.upgrade(cfg, "head")
    assert current_revision() == head
    engine.dispose()
