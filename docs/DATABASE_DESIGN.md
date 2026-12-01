# BYTEVANTA — Database Design

> **Stage 2 (2026-12-01) implemented the users, problems, topics,
> problem_topics and test_cases tables** in migration
> `f864db2d1af2` ("stage2 users problems topics test_cases"),
> verified against PostgreSQL 16 (both system PostgreSQL 16.15 and
> pgserver 16.2) with `alembic upgrade head`, a downgrade/upgrade
> round-trip, and a 20-problem seed. `submissions` and
> `user_problem_progress` are still planned (Stages 3/4) — nothing
> below describes them as shipped. Migrations are one per change,
> never by hand-editing the database.

## 1. Principles

- PostgreSQL only (Supabase Free hosted, or local PostgreSQL 16).
- SQLAlchemy 2.0 models import `app.db.base.Base`; Alembic
  autogenerate reads `Base.metadata`.
- UUID primary keys for users, problems, topics and test cases
  (decided in Stage 2 — the design doc's "integer serial keys for
  problems" option was not taken; UUIDs keep ids unguessable and
  uniform across tables).
- `created_at` / `updated_at` (UTC, `server_default=now()`) on every
  table. Soft-delete is out of scope for the MVP.
- Never store passwords in plain text (Argon2id hash only,
  Stage 2). Never store user code outside the `submissions` table.

## 2. Implemented tables (Stage 2)

### users
| Column | Type | Notes |
| --- | --- | --- |
| id | UUID PK | |
| username | VARCHAR(30), UNIQUE, indexed | 3–30 chars, `[A-Za-z0-9_.-]`, validated in schema |
| email | VARCHAR(255), UNIQUE, indexed | |
| password_hash | VARCHAR(255) NOT NULL | Argon2id, Stage 2 |
| full_name | VARCHAR(100) | nullable |
| avatar_url | VARCHAR(500) | nullable |
| is_active | BOOLEAN DEFAULT TRUE | inactive users cannot log in (generic 401) |
| is_verified | BOOLEAN DEFAULT FALSE | email verification is not built yet |
| last_login_at | TIMESTAMPTZ | nullable, set on successful login |
| created_at / updated_at | TIMESTAMPTZ | |

### problems
| Column | Type | Notes |
| --- | --- | --- |
| id | UUID PK | |
| slug | VARCHAR(100), UNIQUE, indexed | e.g. `sum-of-two-indices` |
| title | VARCHAR(200) NOT NULL | |
| difficulty | VARCHAR(10) NOT NULL | `Easy` / `Medium` / `Hard` — see §2.1 |
| description | TEXT NOT NULL | Markdown, original BYTEVANTA wording |
| constraints | TEXT | nullable |
| input_format / output_format | TEXT | nullable, stdin/stdout style |
| examples | JSON NOT NULL | sample cases `[{input, output, explanation?}]` |
| hints | JSON | nullable, list of strings |
| time_limit_ms | INTEGER DEFAULT 2000 | per-problem limit |
| memory_limit_mb | INTEGER DEFAULT 256 | |
| is_published | BOOLEAN DEFAULT FALSE | draft problems stay hidden |
| created_at / updated_at | TIMESTAMPTZ | |

#### 2.1 Difficulty — VARCHAR + CHECK, not a native enum
`difficulty` is a plain `VARCHAR(10)` with
`CHECK (difficulty IN ('Easy', 'Medium', 'Hard'))`, and `Difficulty`
is a Python `str` enum used by the schemas/services. A native
PostgreSQL enum was deliberately NOT used: it would need a custom
type in the migration and breaks the SQLite test database, while a
CHECK gives the same guarantee on both backends. Stored values are
the title-cased words; the API accepts them case-insensitively and
normalises to these.

#### 2.2 JSON columns — `sa.JSON`
`examples` / `hints` use SQLAlchemy `sa.JSON`, which renders as
`JSON` on PostgreSQL and `TEXT` on SQLite, so the same migration
applies to both. (Note: that is plain `JSON`, not `JSONB` — no
query ever filters inside these columns, so JSONB's indexing buys
nothing here.)

### topics
| Column | Type | Notes |
| --- | --- | --- |
| id | UUID PK | |
| name | VARCHAR(50), UNIQUE | e.g. `Arrays` |
| slug | VARCHAR(50), UNIQUE, indexed | e.g. `arrays` |

### problem_topics (many-to-many)
`problem_id → problems.id ON DELETE CASCADE`,
`topic_id → topics.id ON DELETE CASCADE`. Composite PK
`(problem_id, topic_id)`; index on `topic_id`. (The design doc's
earlier "fixed seed list with a `topic` VARCHAR" sketch was replaced
by a real `topics` table — topics are still a fixed seed list in
Stage 2, just properly normalised.)

### test_cases
| Column | Type | Notes |
| --- | --- | --- |
| id | UUID PK | |
| problem_id | UUID FK → problems.id, ON DELETE CASCADE | index |
| input_data | TEXT NOT NULL | stdin for the run |
| expected_output | TEXT NOT NULL | compared after normalisation (see API_DESIGN) |
| is_sample | BOOLEAN DEFAULT FALSE | sample cases are `is_sample = TRUE`, `is_hidden = FALSE` and are mirrored into `problems.examples` JSON |
| is_hidden | BOOLEAN DEFAULT TRUE | hidden cases are never returned by the API |
| order_index | INTEGER DEFAULT 0 | deterministic run order |
| created_at | TIMESTAMPTZ | |

## 3. Planned tables (Stage 3+)

### submissions
| Column | Type | Notes |
| --- | --- | --- |
| id | INTEGER PK | |
| user_id | UUID FK → users.id | index |
| problem_id | INTEGER FK → problems.id | index |
| language | VARCHAR(20) NOT NULL | `cpp17` / `python3` initially |
| code | TEXT NOT NULL | the exact submitted source |
| status | VARCHAR(20) NOT NULL | `pending` → `accepted` / `wrong_answer` / `time_limit_exceeded` / `runtime_error` / `compilation_error` |
| runtime_ms | INTEGER | NULL until judged |
| memory_kb | INTEGER | NULL until judged |
| failed_test_case | INTEGER | NULL on accept; which hidden case failed |
| created_at | TIMESTAMPTZ | index `(user_id, created_at DESC)` for history |

### user_problem_progress (derived, Stage 4)
`user_id, problem_id, status (solved/attempted), best_runtime_ms,
solved_at` — may start as a view over `submissions` and become a
table only if the query proves slow. Do not build it in Stage 2.

## 4. Indexes (implemented)

- `problems(slug)` unique, `topics(slug)` unique
- `users(username)`, `users(email)` unique
- `problem_topics(topic_id)`
- `test_cases(problem_id)`
- (planned) `submissions(user_id, created_at DESC)`, `submissions(problem_id)`

## 5. Seed data (Stage 2 — done)

20 original problems (7 Easy / 8 Medium / 5 Hard) from the
blueprint catalogue — original statements written for BYTEVANTA,
never copied from LeetCode. 10 topics, 129 test cases (44 sample,
85 hidden). Seeding is `python -m app.db.seed` from `backend/`,
run only after migrations succeed; it is idempotent (upsert by
slug; test cases deleted and recreated per problem), so re-running
creates zero duplicates. Never seed before migrations succeed;
never re-seed after manual menu edits — edit `seed_data.py`.

## 6. Migrations

- One Alembic revision per schema change, generated with
  `alembic revision --autogenerate -m "<change>"`, reviewed by hand
  before applying.
- `alembic upgrade head` on deploy; `alembic current` to verify.
- Never edit an applied migration; write a new one.
- Stage 2 revision: `f864db2d1af2` (initial schema). Verified
  `upgrade head` → `downgrade -1` → `upgrade head` on PostgreSQL 16
  and on the SQLite test database.
- Alembic's `server_default` for timestamps renders as
  `DEFAULT (CURRENT_TIMESTAMP)` in the migration — valid in both
  PostgreSQL and SQLite, which is why the same file applies to both.
