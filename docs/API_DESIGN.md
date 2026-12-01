# BYTEVANTA — API Design

> **Stage 2 (2026-12-01) implemented auth + the problem catalogue**
> (§3–§4 below). The only endpoints that exist in Stage 1 are
> `GET /health` and `GET /api/v1/health`. Everything in §5–§7 is
> still the contract Stage 3+ will implement — do not treat it as
> shipped.

## 1. Conventions

- Base path: `/api/v1`. All responses are JSON.
- Success: `2xx` with the resource body. Errors: consistent
  `{"detail": "..."}` body (validation errors add an `errors` list)
  — enforced by the global exception handlers in Stage 1.
- Auth (Stage 2): **HttpOnly cookie, NOT `Authorization: Bearer`**
  — see §3. This supersedes the Stage 1 note that said Bearer;
  the Bearer idea was dropped deliberately (a cookie-or-Bearer
  hybrid lets a leaked token be replayed from anywhere, so auth is
  cookie-only). Unauthenticated requests to protected routes return
  `401`, wrong-owner access returns `403`. Public reads (problem
  list/detail) need no auth.
- Pagination: `?page=1&page_size=20` (max 50), responses include
  `total` and `total_pages`. Filtering:
  `?difficulty=easy&topic=arrays&search=...`.
- Versioning: breaking changes go to `/api/v2`; v1 is never silently
  changed.

## 2. Implemented (Stage 1)

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| GET | `/health` | — | Service health (canonical) |
| GET | `/api/v1/health` | — | Service health (versioned) |

Response: `{status: "ok", service: "bytevanta-api", version, database, environment}`.
`database` is `"ok"`, `"not-configured"` or `"error"`.

Interactive docs: `/api/docs` (Swagger), `/api/redoc`.

## 3. Implemented — Auth (Stage 2)

| Method | Path | Description |
| --- | --- | --- |
| POST | `/api/v1/auth/register` | `{username, email, password, full_name?}` → 201 `{user}` + auth cookie |
| POST | `/api/v1/auth/login` | `{identifier, password}` (identifier = email OR username) → 200 `{user}` + auth cookie |
| POST | `/api/v1/auth/logout` | Clears the cookie → 200 `{"detail": "Logged out"}` |
| GET | `/api/v1/auth/me` | Current user profile (cookie required) |

Transport (the one coherent strategy — also in
`app/core/security.py` and `app/services/auth_service.py`):

- The JWT lives ONLY in an `HttpOnly` cookie named `access_token`.
  It is never returned in a response body and never stored in
  `localStorage` by the frontend.
- Cookie flags: `HttpOnly`, `SameSite=Lax`, `Path=/`,
  `Max-Age=3600`; `Secure=True` only when
  `ENVIRONMENT=production` (local dev is plain HTTP).
- Frontend fetches with `credentials: "include"`.
- JWT: HS256, `SECRET_KEY` from settings, payload
  `{sub: user id, username, type: "access", iat, exp}`, expiry 1
  hour (`ACCESS_TOKEN_EXPIRE_MINUTES=60`). No sensitive data in the
  payload. Signature, expiry and the `type` claim are all verified.
- CSRF position (Stage 2, stated honestly): `SameSite=Lax` blocks
  cross-site cookie sends on the POSTs that change state, and the
  auth endpoints are POST-only for state changes. That is the
  Stage 2 position; a synchroniser CSRF token is a Stage 3+
  addition.
- Passwords: Argon2id (`argon2-cffi`), 8–128 chars; never stored or
  returned in plain text. Usernames: 3–30 chars, `[A-Za-z0-9_.-]`.
- Login failures are deliberately indistinguishable: unknown
  identifier, wrong password and inactive account all return the
  same generic 401 `"Invalid credentials"`, so login cannot
  enumerate users. Register duplicates are different on purpose:
  `409 "Username already taken"` / `"Email already registered"`.
- Abuse protection: in-memory login rate limiter (no new infra) —
  max 10 failed attempts per (identifier + client IP) per 15
  minutes, then `429` with a `Retry-After` header. Per-process
  memory: it restarts empty with the process and does not survive a
  multi-worker deploy; a Redis-backed limiter is a later-stage
  change.
- CORS: `allow_credentials=True` with an explicit origin list
  (`FRONTEND_URL` + `CORS_ORIGINS`) — never a wildcard origin with
  credentials.

## 4. Implemented — Problems (Stage 2)

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/v1/problems` | List, filter by difficulty/topic/search, sort, paginated |
| GET | `/api/v1/problems/{slug}` | Detail: statement, constraints, sample cases, hints |

List query params: `page` (≥1, default 1), `page_size` (1–50,
default 20), `difficulty` (case-insensitive Easy/Medium/Hard),
`topic` (topic slug or name, case-insensitive), `search`
(case-insensitive substring on title), `sort_by`
(`title`/`difficulty`/`created_at`, default `title`), `sort_order`
(`asc`/`desc`, default `asc`). Difficulty sorts Easy < Medium <
Hard. Published-only; filtering and pagination happen at the DB
level. Response:
`{items: [ProblemSummary], total, page, page_size, total_pages}`.
`ProblemSummary` carries `id, slug, title, difficulty, topics
(names), time_limit_ms, memory_limit_mb, created_at` — no
description, no test cases.

Detail returns `ProblemDetail` (statement, constraints,
input/output format, `examples` — the SAMPLE cases from the
problem's JSON column — hints, limits, timestamps). Unpublished
or unknown slug → 404. **Problem detail never returns hidden test
cases** — the detail path does not even query the `test_cases`
table.

## 5. Planned — Execution & submissions (Stage 3)

| Method | Path | Description |
| --- | --- | --- |
| POST | `/api/v1/problems/{slug}/run` | Run code against sample cases only; returns per-case output |
| POST | `/api/v1/problems/{slug}/submit` | Enqueue judging against hidden cases; returns submission id, status `pending` |
| GET | `/api/v1/submissions/{id}` | Poll a submission: status, runtime, memory, failed case |
| GET | `/api/v1/submissions` | Own submission history, paginated |

Execution flow: API validates → enqueues a Celery job (Redis) →
worker calls Judge0 CE (`JUDGE0_BASE_URL`) per test case → verdict
written to `submissions`. The API never executes code and never
blocks waiting for a verdict. Output comparison normalises trailing
whitespace and line endings; anything else is a wrong answer.

### Verdicts
`accepted`, `wrong_answer`, `time_limit_exceeded`,
`runtime_error`, `compilation_error`. Judge0 status ids map to
these in the worker (Stage 3 decision, recorded then).

## 6. Planned — Profiles & progress (Stage 4)

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/v1/users/{username}` | Public profile: solved counts by difficulty, streak |
| GET | `/api/v1/users/me/stats` | Own detailed stats |

## 7. Rate limits (planned, Stage 3)

Submissions are rate-limited per user (e.g. 10/minute) and the
queue is capped, so one user cannot starve the judge. Exact numbers
are set when the worker lands; the limits live in settings, not in
code constants.
