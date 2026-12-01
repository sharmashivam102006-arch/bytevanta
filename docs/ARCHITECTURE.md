# BYTEVANTA — Architecture

> Status key used in this document: **[IMPLEMENTED]** exists and was
> verified in Stage 1 · **[PLANNED]** designed, not built · **[DESIGN]**
> a decision recorded for a future stage.

## 1. System overview

```
┌──────────────┐      HTTPS       ┌──────────────┐
│   Browser    │ ◄──────────────► │  Next.js 16  │  Vercel (planned)
│              │                  │  App Router  │
└──────────────┘                  └──────┬───────┘
                                         │ REST / JSON
                                         ▼
                                  ┌──────────────┐
                                  │  FastAPI     │  free-tier host (planned)
                                  │  (modular    │
                                  │   monolith)  │
                                  └──────┬───────┘
                        ┌────────────────┼────────────────┐
                        ▼                ▼                ▼
                 ┌────────────┐  ┌────────────┐  ┌──────────────┐
                 │ PostgreSQL │  │   Redis    │  │  Judge0 CE   │
                 │ (Supabase  │  │  + Celery  │  │  (self-      │
                 │  Free /    │  │  workers   │  │   hosted)    │
                 │  local)    │  │ [PLANNED]  │  │  [PLANNED]   │
                 └────────────┘  └────────────┘  └──────────────┘
```

One deployable backend (modular monolith), one frontend, one
database. No microservices, no Kubernetes — a deliberate choice for
a beginner-maintainable codebase that one developer can run locally.

## 2. Frontend architecture — [IMPLEMENTED] shell + Stage 2 product pages + Stage 3A workspace

- **Next.js 16, App Router, React 19, TypeScript strict.**
  `src/app/` holds routes; `layout.tsx` is the shell (header +
  footer). Route types are generated (`LayoutProps<"/">`).
  Stage 2 routes: `/login`, `/register`, `/problems`,
  `/problems/[slug]` (client component fetching after mount, so
  `next build` never touches the backend).
- **Tailwind CSS 4, CSS-first tokens.** Brand tokens live in
  `src/app/globals.css` under `@theme` (`--color-background:
  #090B10`, `--color-surface: #11151D`, `--color-elevated: #171D28`,
  `--color-primary: #8B5CF6`, `--color-secondary: #38BDF8`,
  `--color-foreground: #F8FAFC`, `--color-muted: #94A3B8`,
  `--color-border: #252C38`). Dark-first: `color-scheme: dark`.
  Components use token utilities (`bg-surface`, `text-muted`,
  `border-border`) — never hardcoded hex in components.
- **shadcn/ui-style components** (`src/components/ui/`): `Button`,
  `Badge`, `Card` built on `class-variance-authority` + `clsx` +
  `tailwind-merge` + Radix Slot. `components.json` records the
  shadcn configuration so real shadcn components can be added with
  the CLI later. Monaco Editor is **[IMPLEMENTED]** (Stage 3A):
  `@monaco-editor/react` 4.7.0 + `monaco-editor` 0.58.0, loaded
  client-side only via `next/dynamic(..., { ssr: false })`, bundled
  from `node_modules` (no CDN), in
  `src/components/workspace/` — see the Stage 3A acceptance report.
- **Typed API client** (`src/lib/api.ts`): one `apiFetch<T>` wrapper
  plus a typed `ApiError`; all future calls go through it so the
  base URL, headers and error shape stay in one place. Since Stage 2
  it always sends `credentials: "include"` (cookie auth) and exposes
  typed `registerUser` / `loginUser` / `logoutUser` /
  `getCurrentUser` / `listProblems` / `getProblem` helpers. Public
  config lives in `src/config/site.ts` (`NEXT_PUBLIC_API_URL` only —
  never secrets). `src/types/api.ts` holds shared response types,
  including `UserPublic`, `ProblemSummary`, and `ProblemDetail`.
- **Auth state [IMPLEMENTED] (Stage 2):** `src/context/auth-context.tsx`
  (`AuthProvider`) calls `GET /auth/me` on mount (401 = logged out)
  and exposes `{user, loading, login, register, logout, refresh}`;
  `src/hooks/use-auth.ts` is the consumer hook. No token is ever
  stored client-side — auth lives only in the backend's HttpOnly
  cookie. The header is auth-aware (Login/Register when logged out;
  username + Logout when logged in).
- **Connectivity proof [IMPLEMENTED]:** `src/hooks/use-health.ts` +
  `src/components/shared/health-status.tsx` fetch `GET /health` on
  mount and show Connected / Unavailable honestly — an unreachable
  backend is reported as unavailable, never faked.
- **What is NOT built:** code execution, dashboards, profile page.
  The problem description renders plain text
  (`whitespace-pre-line`) — no Markdown renderer was added in
  Stage 2. Run/Submit are disabled with an honest message until
  execution exists (Stage 3B+).

## 3. Backend architecture — [IMPLEMENTED] foundation

- **FastAPI, application factory** (`app/main.py: create_app()`):
  logging → settings → CORS → exception handlers → routers.
  `app = create_app()` at module level for `uvicorn app.main:app`.
- **Layering (clean separation):**
  - `api/v1/` — thin route handlers only; no business logic.
    Routers register in `api/v1/router.py` under `/api/v1`.
    Stage 2 routers: `health`, `auth`, `problems`.
  - `services/` — business logic, one module per domain
    **[IMPLEMENTED] (Stage 2):** `auth_service.py` (register/login/
    rate limiting), `problem_service.py`.
  - `repositories/` — SQLAlchemy queries, one per aggregate
    **[IMPLEMENTED] (Stage 2):** `user_repository.py`,
    `problem_repository.py` (DB-level filtering/pagination,
    `selectinload` for topics — no N+1).
  - `models/` — SQLAlchemy models **[IMPLEMENTED] (Stage 2):**
    `user.py`, `problem.py`, `topic.py`, `test_case.py`.
  - `schemas/` — Pydantic request/response models (`health`, `auth`,
    `problem`). Responses never expose ORM models, password hashes,
    or test cases.
  - `core/security.py` **[IMPLEMENTED] (Stage 2):** Argon2id
    hashing, HS256 JWT create/decode, auth-cookie helpers.
  - `core/` — `config.py` (pydantic-settings), `logging.py`
    (stdlib JSON lines), `exceptions.py` (global handlers).
  - `db/` — lazy engine, session factory, `get_db` dependency,
    declarative `Base`, `check_database()` for `/health`.
  - `workers/` — placeholder package + README **[PLANNED]**.
- **Configuration [IMPLEMENTED]:** every setting comes from the
  environment (`.env` via pydantic-settings). `SECRET_KEY` has no
  default and production refuses to start without it. `DATABASE_URL`
  is required from Stage 2 — DB endpoints 503 and Alembic refuses
  to run without it. New Stage 2 settings: `access_token_expire_minutes`
  (60), `jwt_algorithm` (`HS256`).
- **Error handling [IMPLEMENTED]:** global handlers for validation
  errors (422), HTTP errors (consistent `{"detail": ...}`) and
  unhandled exceptions (500, generic message, traceback logged
  server-side only). Stage 2 fixed two Stage 1 bugs here: validation
  errors with non-serialisable `ctx` no longer crash with a 500, and
  `exc.headers` (e.g. rate-limit `Retry-After`) are forwarded.
- **CORS [IMPLEMENTED]:** origins from `FRONTEND_URL` (+ optional
  `CORS_ORIGINS`); credentials allowed; no wildcard origin.
- **Health [IMPLEMENTED]:** `GET /health` and `GET /api/v1/health`
  return `{status, service, version, database, environment}`.
  Interactive docs at `/api/docs`.
- **Auth [IMPLEMENTED] (Stage 2):** cookie-only. HS256 JWT
  (1-hour expiry) in an HttpOnly `SameSite=Lax` cookie named
  `access_token` (`Secure` in production); no `Authorization: Bearer`
  fallback, no token in any response body, no client-side token
  storage. `get_current_user` dependency reads the cookie. Login
  rate limit: 10 failed attempts per identifier+IP per 15 min →
  429 (in-memory, per-process). CSRF position: `SameSite=Lax` +
  POST-only state changes; a synchroniser token is Stage 3+.

## 4. Database layer — [IMPLEMENTED] tables + migration (Stage 2)

- SQLAlchemy 2.0, `DeclarativeBase`, Alembic wired to
  `app.core.config` — the migration URL always comes from
  `DATABASE_URL`, never from the placeholder in `alembic.ini`.
- **Stage 2 tables:** `users`, `problems`, `topics`,
  `problem_topics` (many-to-many), `test_cases` — migration
  `f864db2d1af2`, applied to real PostgreSQL 16, rollback-tested.
  See [DATABASE_DESIGN.md](DATABASE_DESIGN.md) for the implemented
  schema. UUID primary keys; difficulty is VARCHAR + CHECK (not a
  native enum, so the migration also applies to SQLite); examples
  and hints are `sa.JSON`.
- **Hidden-test isolation (non-negotiable):** public problem
  endpoints never query `test_cases` — detail responses are built
  from the `problems.examples` JSON column. Test-case access is
  confined to `repositories/`/`services/` for Stage 3 judging.
- **Seed [IMPLEMENTED] (Stage 2):** `python -m app.db.seed`
  (idempotent, upsert by slug) loads the 20 original blueprint
  problems with topics, samples, and hidden cases: 20 problems,
  10 topics, 129 test cases (44 sample, 85 hidden).
- `get_db` returns 503 while no database is configured, so no
  endpoint can silently pretend the database works. In Stage 2,
  `pool_pre_ping=True` replaced the invalid Stage 1 `pool_precheck`
  setting (see the Stage 2 acceptance report, §1).

## 5. Redis + Celery — [PLANNED] (Stage 3C+, corrected in Stage 3B)

- `REDIS_URL` is already a setting; the `workers/` package reserves
  the seam. **Correction (Stage 3B):** Celery is NOT required for
  the Judge0 execution path. Judge0 manages its own queue — its
  Resque workers pull submissions from Judge0's own Redis (see §6).
  The earlier "API → Redis/Celery → worker → Judge0" path was
  wrong: the real path is API → Judge0 REST API → Judge0's internal
  queue → workers → isolate. Celery remains an option for
  BYTEVANTA-side async work only (for example polling submission
  results or sending notifications), not for reaching Judge0.
- Whatever the queue, the API server never executes user code and
  never blocks on a judging run.

## 6. Judge0 integration — [INFRASTRUCTURE READY] (Stage 3B)

- **Stage 3B status:** Judge0 CE v1.13.1 infrastructure is prepared
  and statically validated — dedicated Compose file
  (`infrastructure/docker/docker-compose.judge0.yml`), hardened
  config (`infrastructure/docker/judge0.conf.example`), backend
  settings (`JUDGE0_BASE_URL`, `JUDGE0_AUTH_TOKEN`,
  `JUDGE0_TIMEOUT_SECONDS`), connection check
  (`app/services/judge0_client.py`), and language allowlist
  (`app/services/judge0_languages.py`). See
  `docs/JUDGE0_SETUP.md` and the Stage 3B acceptance report.
  **No Judge0 container has been started** — Docker is not
  installed in the build VM — so execution is still NOT VERIFIED.
- The execution path (Stage 3C, not built yet) is: API → Judge0
  REST API → Judge0's internal Resque/Redis queue → workers →
  isolate sandbox → verdict. No Celery on this path (§5).
- Judge0 CE is self-hosted (Docker) and free/open-source — no paid
  execution service is introduced at any point.
- Judge0 has its own PostgreSQL and Redis on an internal network,
  separate from BYTEVANTA's app database and app Redis.
- **Isolation rule (non-negotiable):** arbitrary user code runs
  only inside Judge0's isolated execution environment, never on the
  API server, never in a worker process, never in the browser.
  The root `docker-compose.yml` deliberately contains no execution
  service; Judge0 has its own compose file under
  `infrastructure/docker/`.
- **Language allowlist (non-negotiable):** the browser sends only
  BYTEVANTA's key (`cpp` / `python` / `java`); the server resolves
  it through `resolve_language()` and submits only the returned
  Judge0 id (54 / 71 / 62 in v1.13.1). A raw `language_id` from the
  client must be rejected. The Judge0 URL must never reach the
  browser (guarded by `tests/test_judge0.py`).

## 7. Deployment — [PLANNED]

- Frontend: Vercel. Backend: a free-tier host (Render free tier is
  the reference; any host that runs `uvicorn` works). Database:
  Supabase Free or local PostgreSQL. Execution: local/self-hosted
  Docker Judge0 CE. Nothing is deployed yet (Stages 1–2); the
  PostgreSQL used for Stage 2 verification runs only on this VM
  (system cluster `16/main` on 5432).

## 8. Decisions and trade-offs

| Decision | Why | Cost |
| --- | --- | --- |
| Modular monolith, not microservices | One developer, one deployable, easy local run | Judging must be queued, not in-process (planned) |
| Next.js 16 + Tailwind 4 (latest) | Shivam's SignSpeak stack; CSS-first tokens | Newer APIs; verified against bundled Next 16 docs |
| FastAPI + SQLAlchemy 2.0 | Shivam's Tavessa/SignSpeak stack | — |
| Judge0 CE in MVP (Stage 3), own Docker judge later | Free, proven, no execution code to write first | Needs a small VPS/self-host for Judge0 |
| No database in Stage 1 | No models exist; honest `not-configured` | First migration landed in Stage 2 (`f864db2d1af2`) |
| No auth in Stage 1 | Scope control; auth is Stage 2 | Shipped in Stage 2: Argon2id + cookie JWT |
| Cookie-only auth, no Bearer fallback | One auth system to keep secure; no client-side token storage | Bearer clients need a Stage 3+ decision if ever required |
| Difficulty as VARCHAR + CHECK, not native enum | Same migration applies to PostgreSQL and SQLite | Native enum would need a second migration to adopt |
| `sa.JSON` (not JSONB) for examples/hints | No queries filter inside these columns | JSONB is a one-line change + migration if ever needed |
