# BYTEVANTA — Stage 2 Acceptance Report

**Stage:** 2 — Authentication, Database & Problem Catalogue
**Date:** 1 December 2026
**Verdict: PASS** — all five milestones (2A–2E) implemented and verified
against real PostgreSQL 16. No Stage 3 work was started.

**Status key used in this report:**
- **[IMPLEMENTED]** — built in Stage 2.
- **[TESTED ✓]** — built and verified by an executed test or live check
  (command and result recorded in this report).
- **[NOT VERIFIED]** — implemented but not verified in this environment;
  the exact gap is stated.
- **[NOT IMPLEMENTED]** — out of scope for Stage 2, deliberately not built.

**Repo state:** `~/workspace/bytevanta/`, git initialised, **zero commits**
— Shivam commits/pushes himself, per his pattern. Nothing was committed
during Stage 2.

---

## 1. Summary of implementation

Stage 2 turns the Stage 1 foundation into a working platform core:

- **[TESTED ✓] 2A — Database foundation.** SQLAlchemy 2.0 typed models
  for users, problems, topics (many-to-many), and test cases; one
  Alembic migration (`f864db2d1af2`) applied to **real PostgreSQL 16**
  (not SQLite, not a mock). Rollback round-trip verified.
- **[TESTED ✓] 2B — Authentication.** Register, login, logout, and
  current-user endpoints. Argon2id password hashing, HS256 JWT access
  tokens (1-hour expiry) delivered as HttpOnly `SameSite=Lax` cookies
  (Secure in production), in-memory login rate limiting.
- **[TESTED ✓] 2C — Problem catalogue API.** Paginated, filterable,
  searchable, sortable problem list (published only) and problem detail
  that returns sample examples only. Hidden test cases are never
  queried on the public path and never appear in any response.
- **[TESTED ✓] 2D — Seed data.** All 20 original blueprint problems
  seeded idempotently with topics, sample cases, and hidden cases.
  Every one of the 129 expected outputs was checked against
  independent reference solvers: 129/129 correct.
- **[TESTED ✓] 2E — Frontend.** `/register`, `/login`, `/problems`,
  `/problems/[slug]`, and an auth-aware header, on the existing dark
  BYTEVANTA design system. No editor, no execution UI (Stage 3).

**PostgreSQL was obtained in this environment** (it did not exist
before Stage 2): `apt-get install postgresql` succeeded after a very
slow `apt-get update` (~25 min, stalled mirror), giving PostgreSQL
**16.15 (Ubuntu)**, cluster `16/main` on port 5432, databases
`bytevanta` and `bytevanta_test`. A `pgserver` embedded PostgreSQL
16.2 was used earlier as a stopgap and is still running as a holder
process; all final verification used the system PostgreSQL 16.15.
See §4 and §10 for exact commands.

**Stage 1 bugs found and fixed during Stage 2** (all real bugs, none
papered over):
1. `backend/app/db/session.py`: `pool_precheck=True` is invalid in
   SQLAlchemy 2.0 / psycopg3 — engine creation crashed the moment a
   real `DATABASE_URL` was set. Latent in Stage 1, which never had a
   database. Fixed to `pool_pre_ping=True` for PostgreSQL, with a
   separate SQLite branch (`check_same_thread=False`).
2. `backend/app/core/exceptions.py`: the validation handler returned
   `exc.errors()` raw; the `ctx` field embeds a non-serialisable
   `ValueError`, so any custom-validator 422 crashed with a 500.
   Fixed by stripping `ctx` and running the result through
   `jsonable_encoder`.
3. `backend/app/core/exceptions.py`: the HTTP handler dropped
   `exc.headers`, so the rate limiter's `Retry-After` never reached
   clients. Fixed to forward headers.
4. `backend/app/db/seed.py`: re-seed skipped test-case deletes because
   of a stale cached `problem.test_cases` collection (129 → 208 rows
   on second run). Fixed with a bulk `delete(TestCase).where(...)` +
   session expiry.
5. `backend/tests/test_config.py`: pydantic-settings quirk — with an
   env var set, a field-name kwarg (`secret_key=""`) is silently
   ignored in favour of the env value; only the alias
   (`SECRET_KEY=""`) overrides. Tests now pass by alias, with a
   comment recording the quirk.

---

## 2. Files created and modified

### Backend — created

| File | Purpose |
| --- | --- |
| `backend/app/models/user.py` | User model (58 lines) |
| `backend/app/models/problem.py` | Problem model (117 lines) |
| `backend/app/models/topic.py` | Topic + `problem_topics` association (59 lines) |
| `backend/app/models/test_case.py` | TestCase model (65 lines) |
| `backend/app/models/__init__.py` | Imports all models (Alembic discovery) |
| `backend/app/core/security.py` | Argon2id hashing, JWT create/decode, cookie helpers (90 lines) |
| `backend/app/schemas/auth.py` | Register/login/me schemas (65 lines) |
| `backend/app/schemas/problem.py` | Problem list/detail schemas (62 lines) |
| `backend/app/repositories/user_repository.py` | User queries (59 lines) |
| `backend/app/repositories/problem_repository.py` | Problem queries, filters, pagination (98 lines) |
| `backend/app/services/auth_service.py` | Register/login/rate limiting (208 lines) |
| `backend/app/services/problem_service.py` | Problem list/detail logic (100 lines) |
| `backend/app/api/v1/dependencies.py` | `get_current_user` cookie auth dependency (30 lines) |
| `backend/app/api/v1/endpoints/auth.py` | Auth routes (63 lines) |
| `backend/app/api/v1/endpoints/problems.py` | Problem routes (51 lines) |
| `backend/app/db/seed_data.py` | The 20 problems + tests, original text (1,033 lines) |
| `backend/app/db/seed.py` | Idempotent seed runner (137 lines) |
| `backend/alembic/versions/f864db2d1af2_stage2_users_problems_topics_test_cases.py` | Initial migration |
| `backend/tests/test_auth.py` | 17 auth tests (227 lines) |
| `backend/tests/test_problems.py` | 16 problem tests (188 lines) |
| `backend/tests/test_db.py` | 9 DB/migration/seed tests (194 lines) |

### Backend — modified

| File | Change |
| --- | --- |
| `backend/requirements.txt` | Added `PyJWT==2.10.1`, `argon2-cffi==23.1.0`, `email-validator==2.2.0` (pinned; nothing downgraded) |
| `backend/app/core/config.py` | Added `access_token_expire_minutes=60`, `jwt_algorithm="HS256"`; production `SECRET_KEY` guard kept |
| `backend/app/core/exceptions.py` | Fixes 2 and 3 above (validation serialisation, header forwarding) |
| `backend/app/db/session.py` | Fix 1 above (`pool_pre_ping`, SQLite branch) |
| `backend/app/api/v1/router.py` | Registered auth + problems routers |
| `backend/alembic/env.py` | Imports `app.models` so autogenerate sees all models |
| `backend/tests/conftest.py` | Isolated test DB, `get_db` override, cookie clearing between tests |
| `backend/tests/test_health.py` | Health now expects `database: "ok"` when configured; unknown-route test |
| `backend/tests/test_config.py` | Fix 5 above (alias quirk) |
| `backend/.env.example`, root `.env.example` | New auth settings documented |
| `docs/DATABASE_DESIGN.md` | Tables marked implemented; enum/JSON type decisions recorded |
| `docs/API_DESIGN.md` | Auth + problems endpoints as implemented; cookie transport noted as superseding the Stage 1 Bearer note |
| `docs/DEVELOPMENT.md` | Seed command, migration commands, test-DB notes |
| `README.md` | Stage 2 status |

### Frontend — created

| File | Purpose |
| --- | --- |
| `frontend/src/context/auth-context.tsx` | `AuthProvider`: `/me` on mount, `{user, loading, login, register, logout, refresh}` (114 lines) |
| `frontend/src/hooks/use-auth.ts` | `useAuth()` hook (9 lines) |
| `frontend/src/app/login/page.tsx` | Login form (144 lines) |
| `frontend/src/app/register/page.tsx` | Registration form (268 lines) |
| `frontend/src/app/problems/page.tsx` | Catalogue: search, filters, pagination (347 lines) |
| `frontend/src/app/problems/[slug]/page.tsx` | Problem detail, client component (241 lines) |

### Frontend — modified

| File | Change |
| --- | --- |
| `frontend/src/types/api.ts` | Added `UserPublic`, `ProblemSummary`, `ProblemDetail`, `ProblemListResponse`, `AuthResponse`, `ProblemExample`, `Difficulty` |
| `frontend/src/lib/api.ts` | `apiFetch` always sends `credentials: "include"`; added `registerUser`, `loginUser`, `logoutUser`, `getCurrentUser`, `listProblems`, `getProblem`; `parseError` tolerates FastAPI 422 array `detail` |
| `frontend/src/components/ui/badge.tsx` | Added `warning` (amber) variant for Medium difficulty |
| `frontend/src/components/layout/site-header.tsx` | Client component, auth-aware: Login/Register when logged out; username (plain span, no profile page exists) + Logout when logged in; "Stage 2" pill |
| `frontend/src/app/layout.tsx` | Wrapped in `AuthProvider`; footer updated to Stage 2 |
| `frontend/src/app/page.tsx` | Disabled "coming soon" buttons replaced with real links to `/problems` and `/login` |

No new frontend dependencies were added. Total new Stage 2 code:
~4,058 lines (backend ~2,935, frontend ~1,123, excluding tests
already counted in those files' totals — see §10 for the `wc -l`
source).

---

## 3. Database schema

PostgreSQL 16, one migration, four tables plus one association table.
All primary keys are UUIDs; all timestamps are UTC `TIMESTAMPTZ`
with `server_default=now()`.

### users

| Column | Type | Notes |
| --- | --- | --- |
| id | UUID PK | |
| username | VARCHAR(30), UNIQUE, indexed | charset `[A-Za-z0-9_.-]`, validated in schema |
| email | VARCHAR(255), UNIQUE, indexed | validated with email-validator |
| password_hash | TEXT NOT NULL | Argon2id only; never a plaintext password |
| full_name | VARCHAR(100), nullable | |
| avatar_url | VARCHAR(500), nullable | |
| is_active | BOOLEAN, default True | inactive accounts cannot log in |
| is_verified | BOOLEAN, default False | no verification flow yet — see §16 |
| created_at / updated_at | TIMESTAMPTZ | `updated_at` on-update |
| last_login_at | TIMESTAMPTZ, nullable | set on successful login |

### problems

| Column | Type | Notes |
| --- | --- | --- |
| id | UUID PK | |
| title | VARCHAR(200) NOT NULL | |
| slug | VARCHAR(100), UNIQUE, indexed | e.g. `sum-of-two-indices` |
| description | TEXT NOT NULL | original BYTEVANTA text, stdin/stdout style |
| difficulty | VARCHAR(10) NOT NULL | `Easy` / `Medium` / `Hard`, enforced by `CHECK (difficulty IN (...))` |
| constraints | TEXT, nullable | |
| input_format | TEXT, nullable | |
| output_format | TEXT, nullable | |
| examples | JSON NOT NULL | list of `{input, output, explanation?}` — sample cases only |
| hints | JSON, nullable | list of strings |
| time_limit_ms | INTEGER, default 2000 | |
| memory_limit_mb | INTEGER, default 256 | |
| is_published | BOOLEAN, default False | unpublished problems return 404 publicly |
| created_at / updated_at | TIMESTAMPTZ | |

**Type decisions (recorded):** difficulty is VARCHAR + CHECK, not a
native PostgreSQL enum, so the same migration applies to SQLite
(the test fallback) — Python `Difficulty` str enum in schemas/services
holds the canonical values. `examples`/`hints` use `sa.JSON`, which
renders as plain `JSON` on PostgreSQL (not `JSONB` — see §16); no
query filters inside these columns, so JSONB buys nothing today.

### topics + problem_topics

| Column | Type | Notes |
| --- | --- | --- |
| topics.id | UUID PK | |
| topics.name | VARCHAR(50), UNIQUE | e.g. `Arrays` |
| topics.slug | VARCHAR(50), UNIQUE, indexed | e.g. `arrays` |
| problem_topics.problem_id | UUID FK → problems.id, ON DELETE CASCADE | composite PK with topic_id |
| problem_topics.topic_id | UUID FK → topics.id, ON DELETE CASCADE | indexed |

A problem may belong to multiple topics; 26 problem–topic links
seeded. 10 topics exist (the 14 blueprint topics minus Greedy,
Backtracking, Sorting, Queues — no seeded problem uses them yet;
they remain available as filter options on the frontend).

### test_cases

| Column | Type | Notes |
| --- | --- | --- |
| id | UUID PK | |
| problem_id | UUID FK → problems.id, ON DELETE CASCADE, indexed | |
| input_data | TEXT NOT NULL | stdin for the run |
| expected_output | TEXT NOT NULL | |
| is_sample | BOOLEAN, default False | sample cases are `is_sample=True, is_hidden=False` |
| is_hidden | BOOLEAN, default True | |
| order_index | INTEGER, default 0 | deterministic run order |
| created_at | TIMESTAMPTZ | |

**Hidden-case isolation:** the public problem endpoints never query
the `test_cases` table at all — detail responses are built from the
`problems.examples` JSON column. Test-case retrieval lives only in
`repositories/`/`services/` for future Stage 3 judging. Verified by
test and by live grep (§7, §9, §11).

**Relationships:** `Problem.topics` (many-to-many, selectin-loaded),
`Problem.test_cases` (one-to-many, `cascade="all, delete-orphan"`),
`TestCase.problem`. Deleting a problem deletes its test cases and its
topic links (verified by test).

**Known schema limitation:** boolean/integer defaults are Python-side
(`default=`), not `server_default` — raw-SQL inserts that omit them
would fail NOT NULL; all ORM use is unaffected. See §16.

---

## 4. Migration details

- **Revision:** `f864db2d1af2` —
  `backend/alembic/versions/f864db2d1af2_stage2_users_problems_topics_test_cases.py`
  (autogenerated with `alembic revision --autogenerate`, then
  hand-reviewed: `sa.Uuid()` → native `uuid` on PostgreSQL,
  `CHAR(32)` on SQLite; `CHECK` constraint present; unique indexes on
  `users.username`, `users.email`, `problems.slug`, `topics.slug`;
  composite PK + CASCADE FKs on `problem_topics`; index on
  `test_cases.problem_id`; FK `ON DELETE CASCADE` on test cases).
- **Applied to:** system PostgreSQL 16.15 (`bytevanta` DB) and
  pgserver PostgreSQL 16.2 — `alembic current` → `f864db2d1af2 (head)`
  on both. Verified by the parent agent on 1 Dec 2026:
  `DATABASE_URL='postgresql+psycopg://root@/bytevanta?host=/var/run/postgresql'
  .venv/bin/alembic current` → `f864db2d1af2 (head)`.
- **Rollback tested:** `alembic downgrade -1` drops all tables,
  `alembic upgrade head` restores head — verified on both PostgreSQL
  instances and on SQLite. The automated migration test in the suite
  runs on a throwaway SQLite file (isolated by design); the
  PostgreSQL round-trip was verified manually and recorded here.
- **Pre-Stage 2 state:** `alembic history` was empty in Stage 1;
  this is the first and only migration.
- Alembic remains wired to `Settings` + `Base.metadata`; the URL
  always comes from `DATABASE_URL`, never from `alembic.ini`.

---

## 5. Authentication architecture

**Transport — HttpOnly cookies (the one coherent strategy).**
`POST /auth/register` and `POST /auth/login` set a cookie named
`access_token`: `HttpOnly`, `SameSite=Lax`, `Secure=True` only when
`ENVIRONMENT=production`, `Path=/`, `Max-Age=3600`. The frontend
sends `credentials: "include"` on every API call. **No token appears
in any response body, and nothing is stored in `localStorage` or
`sessionStorage`. There is deliberately no `Authorization: Bearer`
fallback** — a hybrid would be two auth systems to keep secure, so
Stage 2 is cookie-only, documented in code and in `API_DESIGN.md` §3.

**Tokens.** HS256 JWT, signed with `SECRET_KEY` from settings.
Payload: `{sub: user UUID, username, type: "access", iat, exp}`,
expiry 60 minutes (`access_token_expire_minutes=60`,
`jwt_algorithm="HS256"` in settings). No sensitive data in the
payload. Verification checks signature, expiry, and the `type`
claim; a token with the wrong type is rejected (tested).

**Password hashing.** Argon2id via `argon2-cffi` (maintained
library). Hashes verified to start with `$argon2id$`. Plaintext
passwords are never stored and `password_hash` is never serialised.

**Registration.** Validates username (3–30 chars,
`^[A-Za-z0-9_.-]+$`), email (email-validator), password (8–128
chars), optional `full_name`. Duplicate username → 409
`"Username already taken"`; duplicate email → 409 (naming the field
is deliberate — registration is not a login oracle; see §9).
Returns 201 with `{user: UserPublic}` and sets the cookie, so a new
user is logged in immediately.

**Login.** Accepts `identifier` (email *or* username) + password.
Wrong password, unknown identifier, and inactive account all return
the identical generic 401 `"Invalid credentials"` — no account
enumeration. On success, `last_login_at` is updated (verified live:
`null` after register, set after login).

**Current user.** `GET /auth/me` via the `get_current_user`
dependency: reads the cookie, decodes the JWT, loads the user, and
rejects missing / invalid / expired / wrong-type tokens and inactive
accounts with 401.

**Logout.** `POST /auth/logout` clears the cookie (tested).

**Production safety.** The Stage 1 guard is intact:
`ENVIRONMENT=production` without `SECRET_KEY` refuses to start
(`Settings.validate()`). The test secret
(`test-secret-key-for-tests-only`) exists only in test environment
variables, never in code defaults or `.env.example`.

**Abuse protection.** In-memory login rate limiter in the auth
service: 10 failed attempts per (identifier + IP) per 15 minutes →
429 with a `Retry-After` header (tested: 10× 401 then 429). It is
per-process and resets on restart, and will not survive multi-worker
deployments — documented as a Stage 3+ Redis-backed change. No
additional infrastructure was introduced for it.

**CSRF position (honest, not oversold).** Stage 2 relies on
`SameSite=Lax` plus POST-only state-changing auth endpoints. A
synchroniser CSRF token is a Stage 3+ addition; the report does not
claim cookie auth is CSRF-proof.

**Extensibility.** The JWT `type` claim and the `security.py`
helpers are structured so refresh tokens can be added later (a
`type: "refresh"` token with its own cookie/expiry) without changing
the access-token path. No OAuth or social login was introduced.

---

## 6. API endpoint documentation

Base path `/api/v1`. All responses JSON. Errors are
`{"detail": "..."}` (validation errors add an `errors` list).
CORS: `allow_credentials=True` with an explicit origin list from
`FRONTEND_URL` (+ `CORS_ORIGINS`) — no wildcard origin with
credentials (verified unchanged from Stage 1).

### Auth — [TESTED ✓]

| Method | Path | Auth | Request | Success | Errors |
| --- | --- | --- | --- | --- | --- |
| POST | `/api/v1/auth/register` | — | `{username, email, password, full_name?}` | 201 `{user}` + cookie | 409 duplicate, 422 validation |
| POST | `/api/v1/auth/login` | — | `{identifier, password}` | 200 `{user}` + cookie | 401 generic, 422, 429 rate-limited |
| POST | `/api/v1/auth/logout` | — | — | 200 + cookie cleared | — |
| GET | `/api/v1/auth/me` | cookie | — | 200 `UserPublic` | 401 missing/invalid/expired token |

`UserPublic`: `{id, username, email, full_name, avatar_url,
is_active, is_verified, created_at, last_login_at}` — no
`password_hash`, no token.

### Problems — [TESTED ✓]

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| GET | `/api/v1/problems` | — | Published-only list, paginated/filtered/sorted |
| GET | `/api/v1/problems/{slug}` | — | Problem detail, samples only |

**`GET /api/v1/problems` query parameters:**

| Param | Default | Rules |
| --- | --- | --- |
| `page` | 1 | ≥ 1 |
| `page_size` | 20 | 1–50 (100 correctly returns 422 — verified live) |
| `difficulty` | — | `Easy` / `Medium` / `Hard`, case-insensitive |
| `topic` | — | topic slug or name, case-insensitive |
| `search` | — | case-insensitive substring on title |
| `sort_by` | `title` | `title` / `difficulty` / `created_at` |
| `sort_order` | `asc` | `asc` / `desc` |

Difficulty sorting is Easy < Medium < Hard (CASE expression).
Filtering and pagination happen at the database level
(`limit`/`offset`); topics are `selectinload`ed — no N+1 queries.
Response: `{items: [ProblemSummary], total, page, page_size,
total_pages}`. `ProblemSummary`: `{id, slug, title, difficulty,
topics: [names], time_limit_ms, memory_limit_mb, created_at}` — no
description, no test cases.

**`GET /api/v1/problems/{slug}`** returns `ProblemDetail`: `{id,
slug, title, description, difficulty, topics, constraints,
input_format, output_format, examples (samples only), hints,
time_limit_ms, memory_limit_mb, is_published, created_at,
updated_at}`. Unknown slug → 404; unpublished → 404. The response
contains no `test_cases` key at all (verified live — see §7).

**Not implemented in Stage 2:** `POST /api/v1/problems` (create),
any submission/run endpoints, profiles/stats. No auth is required
for public problem reads, per the Stage 1 design.

---

## 7. Seed-data verification

**Source:** the 20 problems were extracted from the blueprint PDF
(`~/workspace/your_files/leetcode-like-platform-blueprint/leetcode-like-platform-blueprint.pdf`,
pages 12–13) with a PDF text extractor. Titles, levels, topics, and
edge cases are the blueprint's; **all descriptions, examples, and
test data were written originally for BYTEVANTA** in stdin/stdout
style (the blueprint's MVP recommendation) — no LeetCode text was
copied.

**Command:** `cd backend && python -m app.db.seed` (upsert by slug
for problems/topics; test cases delete-and-recreate per problem).

**Verified counts** (system PostgreSQL 16.15, `bytevanta` DB,
queried by the parent agent on 1 Dec 2026):

| Check | Result |
| --- | --- |
| Problems | **20** (7 Easy, 8 Medium, 5 Hard — matches the blueprint mix) |
| Topics | **10** |
| Problem–topic links | **26** |
| Problems without topics | **0** |
| Test cases | **129** (44 sample, 85 hidden) |
| Users in dev DB after live checks | **0** (the `livecheck` test user was deleted) |
| Seed run twice | **identical counts** — 0 duplicates (idempotent) |

**Expected-output correctness:** all 129 expected outputs were
checked against independent reference solvers
(`/tmp/verify_seed.py`, ephemeral scratch, not in the repo):
**129/129 correct.** The check caught one real error before
seeding — Trapping Rain Water `[5,1,1,1,1,1,5]` traps **20**, not
the 16 first written — fixed before the seed landed.

**The 20 problems** (slug — level — topics):
1. `sum-of-two-indices` — Easy — Arrays, Hashing
2. `reverse-the-words` — Easy — Strings
3. `valid-bracket-sequence` — Easy — Stack
4. `best-day-to-trade` — Easy — Arrays
5. `climb-the-steps` — Easy — Dynamic Programming
6. `merge-two-sorted-lists` — Easy — Linked Lists, Arrays
7. `first-bad-version` — Easy — Binary Search
8. `group-the-anagrams` — Medium — Hashing, Strings
9. `longest-streak-without-repeat` — Medium — Strings
10. `product-except-self` — Medium — Arrays
11. `coin-change-fewest-coins` — Medium — Dynamic Programming
12. `number-of-islands` — Medium — Graphs
13. `course-order` — Medium — Graphs
14. `k-largest-elements` — Medium — Heap
15. `rotated-array-search` — Medium — Binary Search
16. `trapping-rain-water` — Hard — Arrays, Stack
17. `median-of-two-sorted-arrays` — Hard — Binary Search
18. `word-ladder-length` — Hard — Graphs
19. `largest-rectangle-in-histogram` — Hard — Stack
20. `edit-distance` — Hard — Dynamic Programming, Strings

Each problem carries 2–3 sample examples, 1–2 hints, constraints,
input/output formats, and 3–5 hidden cases covering the blueprint's
listed edge cases plus one larger/performance case.

**Hidden-case protection, live:** `GET /problems/sum-of-two-indices`
returned 3 examples and no `test_cases` key; grepping the live
detail responses for hidden-case strings (`"98 99"`, `"xxx"`,
`"cot"` — a hidden word-ladder chain word) returned **0 matches**.
The suite also contains a dedicated hidden-leak test asserting
hidden input/output strings never appear in list or detail
responses.

**Not verified:** reference solutions were verified by the
independent-solver check above, but no *submitted* solution has been
run against the hidden cases yet — that requires the Stage 3 judge.
The seed data is ready for it; the claim is about the data, not
about judging.

---

## 8. Frontend pages and components

All pages use the existing dark tokens only (`bg-surface`,
`text-muted`, `border-border`, …); no hardcoded hex in components.
No new dependencies. `credentials: "include"` on every API call;
no token is ever stored client-side.

| Route | What it does | Status |
| --- | --- | --- |
| `/` | Home shell, updated: real links to `/problems` and `/login`; copy states auth + catalogue are live, editor/judging planned; HealthStatus card kept | [TESTED ✓] serves 200 |
| `/register` | Username, email, full name (optional), password + confirm, Eye/EyeOff visibility toggles, client validation matching the backend, inline messages, server-error banner (409 duplicates named), loading state, redirect to `/problems` on success, link to `/login` | [TESTED ✓] serves 200; build + typecheck pass |
| `/login` | Email-or-username + password, visibility toggle, loading state, generic error only, link to `/register`. **No remember-me checkbox** — no persistent-login behaviour exists, so offering one would be dishonest | [TESTED ✓] serves 200 |
| `/problems` | Search (300 ms debounce), difficulty buttons, topic select, sort select (Title / Difficulty / Newest), Prev/Next + "Page x of y" pagination (page_size 20), loading skeletons, error state with Retry, empty state; rows link to detail with difficulty badge (Easy green / Medium amber / Hard red), topic labels, time/memory limits | [TESTED ✓] serves 200 |
| `/problems/[slug]` | Title, difficulty badge, topics, description (plain text, `whitespace-pre-line` — no Markdown renderer added), constraints, input/output formats, sample examples in `<pre>` blocks, hints in `<details>`, time/memory limits; loading, error, and 404 states. **No editor, no run/submit buttons, no fake execution controls** | [TESTED ✓] serves 200 |

**Implementation notes:**
- Detail page is a **client component** using `useParams`: it
  fetches after mount, so `npm run build` never touches the backend
  and cannot fail when the backend is down. Next 16 requires a
  `<Suspense>` boundary around `useParams` on a dynamic route (the
  project has `cacheComponents: true`); the page wraps content in
  one and keys the inner component by slug so navigating between
  problems remounts with a fresh loading state. The route builds as
  a Partial Prerender.
- **Topic filter:** no `GET /topics` endpoint exists, so the 14
  blueprint topics are hardcoded as filter options and passed as the
  `topic` query param; filtering itself is server-side. A
  `GET /topics` endpoint would replace this (Stage 3+ candidate).
- **Auth state:** `AuthProvider` (context) calls `GET /auth/me` on
  mount (401 = logged out, not an error) and exposes
  `{user, loading, login, register, logout, refresh}`. The header
  shows Login/Register when logged out, and the username as a plain
  span (deliberately not a link — no profile page exists) + Logout
  when logged in. Logout calls the endpoint, then routes to `/`.
- Descriptions render as plain text; no Markdown/KaTeX renderer was
  added (a dependency for Stage 2 was not justified).

---

## 9. Security review

Reviewed against the brief's §9 checklist. Verdict per item:

| # | Item | Result |
| --- | --- | --- |
| 1 | Password hashing | **Pass.** Argon2id via `argon2-cffi`; hashes verified `$argon2id$…`; plaintext never stored, hash never serialised. |
| 2 | JWT validation | **Pass.** HS256, signature + expiry + `type: "access"` claim verified; expired/invalid/wrong-type tokens → 401 (all tested). |
| 3 | Secret management | **Pass.** `SECRET_KEY` from env only, no default; production refuses to start without it; test secret only in test env vars; no `.env` files in the repo; no secret values found by scan. |
| 4 | Authentication expiration | **Pass.** 1-hour JWT expiry = 1-hour cookie `Max-Age`; expired token tested → 401. No refresh tokens yet (by design). |
| 5 | Duplicate account handling | **Pass.** Duplicate username/email → 409, tested; login stays generic (no enumeration). |
| 6 | SQL injection protection | **Pass.** All queries via SQLAlchemy ORM with bound parameters; no string-built SQL anywhere in new code. |
| 7 | Public API information exposure | **Pass.** Public schemas exclude `password_hash` and all test-case data; detail responses contain no `test_cases` key; hidden strings grep-tested absent (0 matches, live). |
| 8 | Hidden test-case isolation | **Pass.** Public endpoints never query `test_cases`; test-case access is confined to `repositories/`/`services/` for Stage 3. |
| 9 | Unpublished problem access | **Pass.** List is published-only; unpublished detail → 404 (tested). |
| 10 | CORS and cookie configuration | **Pass.** `allow_credentials=True` with explicit origins only; cookie `HttpOnly`, `SameSite=Lax`, `Secure` in production. |
| 11 | Error message information leakage | **Pass.** Login errors are generic; unhandled errors return `"Internal server error"` with tracebacks logged server-side only; 422 `ctx` serialisation crash fixed (§1). |
| 12 | Frontend authentication state | **Pass.** State comes only from `GET /auth/me` via cookie; no client-side token storage; header reflects the real state. |
| 13 | Rate limiting / abuse protection | **Partial — documented.** In-memory login limiter (10 failures / identifier+IP / 15 min → 429 + `Retry-After`, tested). Per-process, resets on restart, not multi-worker-safe. Redis-backed limiting is a Stage 3+ change. Registration has no rate limit yet — noted as a follow-up. |

**CSRF — honest limitation, not a pass claim.** Stage 2 relies on
`SameSite=Lax` + POST-only state-changing auth endpoints. A
synchroniser CSRF token is a Stage 3+ addition. The report does not
claim cookie auth is CSRF-proof.

**Other honest limits:** no email verification flow (`is_verified`
defaults False and nothing sets it); no forgot-password flow (no
endpoint exists); no account lockout beyond the rate limiter.

---

## 10. Exact commands executed

All commands below were actually run in this environment on
1 Dec 2026 (times UTC). Outputs are summarised in §11–§15; full
logs live in the backend child's working notes only where stated.

**PostgreSQL provisioning:**
```bash
apt-get update -qq            # ~25 min, stalled mirror; some index files failed, old ones used
apt-get install -y postgresql # SUCCEEDED — PostgreSQL 16.15 (Ubuntu), cluster 16/main
pg_ctlcluster 16 main start   # cluster online on 5432
# created role root (SUPERUSER, peer auth) and databases bytevanta + bytevanta_test
pip install pgserver          # 0.1.4, fallback used while apt was stuck — PG 16.2, socket-only
```

**Backend setup and migration:**
```bash
cd backend && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
alembic revision --autogenerate -m "stage2 users problems topics test_cases"
alembic upgrade head
alembic current               # -> f864db2d1af2 (head)
alembic downgrade -1 && alembic upgrade head   # rollback round-trip
python -m app.db.seed         # twice; counts identical (20 / 10 / 129)
```

**Backend tests:**
```bash
cd backend
BYTEVANTA_TEST_DATABASE_URL='postgresql+psycopg://root@/bytevanta_test?host=/var/run/postgresql' \
  SECRET_KEY=test-secret-key-for-tests-only .venv/bin/python -m pytest
# also: SECRET_KEY=test-secret-key-for-tests-only .venv/bin/python -m pytest   (SQLite fallback)
```

**Frontend checks:**
```bash
cd frontend
npx tsc --noEmit
npm run lint
npm run build
npm run dev -- --port 3000    # smoke test only, then stopped
```

**Live verification (parent agent, 1 Dec 2026):**
```bash
# backend on seeded system-PG bytevanta, port 8000
DATABASE_URL='postgresql+psycopg://root@/bytevanta?host=/var/run/postgresql' \
  SECRET_KEY=live-check-secret-2026-12-01 ENVIRONMENT=development \
  FRONTEND_URL=http://localhost:3000 .venv/bin/python -m uvicorn app.main:app --port 8000
curl http://127.0.0.1:8000/health
curl -c cookies.txt -X POST /api/v1/auth/register -d '{...}'
curl -b cookies.txt /api/v1/auth/me
curl 'http://127.0.0.1:8000/api/v1/problems?page=1&page_size=5&difficulty=Easy'
curl http://127.0.0.1:8000/api/v1/problems/sum-of-two-indices
grep -c "98 99" detail.json   # 0
psql -h /var/run/postgresql -U root -d bytevanta \
  -c "DELETE FROM users WHERE username='livecheck';"  # test user removed
```

---

## 11. Backend test results — [TESTED ✓]

**Full suite: 49 passed, 0 failed** (Stage 1 had 7 tests).

- With PostgreSQL test DB:
  `BYTEVANTA_TEST_DATABASE_URL='postgresql+psycopg://root@/bytevanta_test?host=/var/run/postgresql'
  SECRET_KEY=test-secret-key-for-tests-only .venv/bin/python -m pytest -q`
  → **49 passed** in ~11 s (re-run by the parent agent: 49 dots,
  0 failures).
- With SQLite fallback (no `BYTEVANTA_TEST_DATABASE_URL`):
  → **49 passed** as well.
- Breakdown: health 3, config 4, auth 17, problems 16,
  DB/migration/seed 9.

**Auth tests (17):** register 201 + cookie set + no `password_hash`
in body; duplicate username 409; duplicate email 409; invalid email
422; weak password 422; overlong password 422; invalid username
422; login by email; login by username; wrong password → generic
401; unknown identifier → same generic 401; inactive account → 401;
`/me` 200; `/me` missing JWT 401; invalid JWT 401; expired JWT 401;
wrong-type JWT 401; logout clears cookie; rate limit 10× 401 then
429 with `Retry-After`.

**Problem tests (16):** list published-only; pagination
(`page`/`total`/`total_pages`); difficulty filter; topic filter
(`topic=arrays` → 5 problems); search; difficulty sort
(Easy < Medium < Hard); detail returns samples only; unknown slug
404; unpublished problem 404; hidden-test protection (hidden input
strings absent from responses); 422s for bad `page_size`/sort.

**DB tests (9):** unique constraints (username/email/slug);
CHECK constraint on difficulty; relationships
(problem ↔ topics, problem ↔ test cases); cascade delete;
seed idempotency (run twice, counts unchanged); migration
round-trip on a throwaway DB; seed mix (7/8/5).

**Live verification (in addition to tests):** register 201 with
`set-cookie: access_token=…; HttpOnly; Max-Age=3600; Path=/;
SameSite=lax`; login 200 with `last_login_at` set; `/me` with
cookie 200, without cookie 401; wrong password 401; duplicate
register 409; `topic=arrays` → 5 problems; difficulty sort →
7 Easy, 8 Medium, 5 Hard; `page=2&page_size=5` → page 2 of 4,
total 20; `search=median` → 1; unknown slug 404; word-ladder
detail 200 with 2 examples and 0 matches for the hidden word
`"cot"`. One live-check mistake worth recording: the first topic
query used `page_size=100` and correctly received 422 (max is 50)
— the test was wrong, not the API.

**Warnings (non-blocking):** 1 Starlette `TestClient`
DeprecationWarning (pre-existing, Stage 1); 1
`PytestCollectionWarning` — pytest tries to collect the `TestCase`
model class as a test class because of its name (harmless; the
model name is the correct domain name, so it is documented rather
than renamed).

---

## 12. Frontend typecheck results — [TESTED ✓]

```bash
cd frontend && npx tsc --noEmit
```
**Pass, exit 0, no errors** (verified by the frontend agent and
re-run by the parent agent on 1 Dec 2026).

---

## 13. Lint results — [TESTED ✓]

```bash
cd frontend && npm run lint
```
**Pass, exit 0, no errors** (re-run by the parent agent).
During the build, 3 `react-hooks/set-state-in-effect` errors were
found and fixed by moving state updates out of effect bodies into
promise callbacks / event handlers (this is why the problems list
uses a single discriminated-union `ListState`).

---

## 14. Production build results — [TESTED ✓]

```bash
cd frontend && npm run build
```
**Pass, exit 0** (re-run by the parent agent, backend down —
the build does not depend on the backend). Compiled in ~8 s,
TypeScript in ~4.7 s, 8/8 static pages generated:

| Route | Type |
| --- | --- |
| `/` | Static |
| `/login` | Static |
| `/register` | Static |
| `/problems` | Static |
| `/problems/[slug]` | Partial Prerender |
| `/_not-found` | Static |

**Frontend smoke test (live, curl only):** dev server on
`http://localhost:3000` returned **HTTP 200** for `/`, `/login`,
`/register`, `/problems`, `/problems/sum-of-two-indices`; the
problems page HTML contains "Browse the catalogue" and "Stage 2".
Servers were stopped afterwards; nothing is left running except
the two PostgreSQL instances (§16).

---

## 15. Manual browser testing results

**[NOT VERIFIED] — no browser testing was performed.** Neither the
backend agent, the frontend agent, nor the parent agent has a live
browser tool in this environment; all frontend verification is
`curl` + build/typecheck/lint. Shivam should open
`http://localhost:3000` with the backend running and confirm: the
header shows "Connected" (backend health card), register → lands
on `/problems` logged in, login/logout round-trip, filters and
pagination update the list, and a problem detail page renders
samples and hints. This is the first thing to check by hand before
demoing Stage 2.

---

## 16. Known limitations

1. **No browser testing** (§15) — the honest gap; curl-only
   verification.
2. **`sa.JSON` renders as plain `JSON`, not `JSONB`, on
   PostgreSQL.** No queries filter inside these columns, so JSONB
   buys nothing today, but if the parent wants `postgresql.JSONB`
   explicitly it is a one-line model change + new migration.
3. **Boolean/integer defaults are Python-side** (`default=`), not
   `server_default` — raw-SQL inserts omitting them would fail
   NOT NULL; all ORM use is unaffected.
4. **`server_default` renders as `DEFAULT (CURRENT_TIMESTAMP)`**
   in the migration — valid on both PostgreSQL and SQLite,
   deliberately portable.
5. **Rate limiter is in-memory per process** — resets on restart,
   not multi-worker-safe; Redis-backed limiting is a Stage 3+
   change. Registration has no rate limit yet.
6. **No email verification flow** — `is_verified` defaults False
   and nothing sets it. No forgot-password flow.
7. **No `GET /topics` endpoint** — the frontend hardcodes the 14
   blueprint topics as filter options (filtering itself is
   server-side). 4 of the 14 topics (Greedy, Backtracking, Sorting,
   Queues) have no seeded problem yet.
8. **No CSRF synchroniser token** — Stage 2 relies on
   `SameSite=Lax` + POST-only state changes (§9).
9. **PostgreSQL lives only on this VM** (system cluster `16/main`
   on 5432, plus the pgserver 16.2 holder, pid 5807, socket-only in
   `/tmp/pgserver_data`). It is not deployed anywhere; the dev
   databases are seeded locally. The pgserver holder and `/tmp`
   scratch files are ephemeral and may be discarded — the system
   cluster is the durable one.
10. **Docker is still not installed in this VM** — `docker-compose`
    was not re-validated in Stage 2 (unchanged from Stage 1).
11. **Pytest collection warning** for the `TestCase` model name
    (§11) — harmless, documented, not renamed.

---

## 17. Incomplete tasks

Everything outside Stage 2, by design — **none of it was started:**

- Monaco editor, code execution, Judge0 integration, Celery
  workers, Redis queues, submissions and judging (Stage 3).
- `POST /api/v1/problems` (admin/problem creation), profiles and
  public user pages, user statistics, streaks, leaderboards
  (Stage 4+).
- Refresh tokens (architecture is ready; not implemented).
- Email verification, forgot-password, `GET /topics`, CSRF
  synchroniser token, registration rate limiting (follow-ups
  listed in §16).
- Any deployment (Vercel/Render/Supabase), git commit/push.
- Manual browser testing (§15).

Nothing from Stage 3 was started. No Stage 1 functionality was
removed; the Stage 1 health endpoints and shell still work
(`GET /health` → `database: "ok"` now that a database is
configured).

---

## 18. Confirmation — no paid services or APIs introduced

**Confirmed.** Everything added in Stage 2 is free and
open-source: `argon2-cffi`, `PyJWT`, `email-validator`
(all permissively licensed, pinned in `requirements.txt`); no paid
API, no paid auth provider (no Clerk, Auth0, or Firebase), no
proprietary execution service, no payment integration. PostgreSQL
16 is the local install from Ubuntu's repositories; the database
remains Supabase Free / local PostgreSQL per the Stage 1 plan.
No mock execution results exist anywhere — no execution exists at
all yet. No secrets were committed (`.env` files absent; secret
scan clean).

---

## 19. Confirmation — Stage 3 was not started

**Confirmed.** No Monaco editor, no Judge0 code or configuration,
no code execution path, no Celery worker, no submission model or
endpoint, no Redis queue usage, no leaderboard or streak code.
The `workers/` package remains a placeholder with its README, and
`JUDGE0_BASE_URL` remains an unused setting, exactly as in
Stage 1. The recommended next stage is **Stage 3: Monaco editor +
code execution via self-hosted Judge0 CE + submissions** — scoped
and approved separately, not begun here.

---

## Appendix — how to run Stage 2 locally

```bash
# PostgreSQL must be running locally (system cluster 16/main on 5432
# on this VM; on a fresh machine install PostgreSQL or use docker compose)
# Backend
cd backend && source .venv/bin/activate
cp .env.example .env   # set DATABASE_URL + SECRET_KEY
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend && npm install && npm run dev   # http://localhost:3000
```

Test database: set `BYTEVANTA_TEST_DATABASE_URL` to a throwaway
PostgreSQL database (e.g. `bytevanta_test`) before running pytest;
without it, tests use a temporary SQLite file.
