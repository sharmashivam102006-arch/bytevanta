# BYTEVANTA — Stage 1 Acceptance Report

**Stage:** 1 — Project Foundation & Architecture
**Date:** 1 December 2026
**Verdict: PASS with noted limitations** — every Stage 1 requirement
is implemented and verified except Docker validation, which could
not run in this environment (see §7). No Stage 2 work was started.

---

## 1. Files and folders created

Location: `~/workspace/bytevanta/` (monorepo; git initialised, not
committed — Shivam commits/pushes himself).

```
bytevanta/
├── .env.example                  root env documentation (placeholders)
├── .gitignore                    env files, venvs, node_modules, build output
├── README.md                     vision, stack, structure, setup, roadmap
├── docker-compose.yml            optional local PostgreSQL + Redis (dev profile)
├── frontend/                     Next.js 16 app
│   ├── .env.example, components.json, eslint.config.mjs
│   ├── next.config.ts, package.json, tsconfig.json
│   ├── src/app/                  globals.css (brand tokens), layout.tsx, page.tsx
│   ├── src/components/ui/        button.tsx, badge.tsx, card.tsx
│   ├── src/components/layout/    site-header.tsx
│   ├── src/components/shared/    health-status.tsx
│   ├── src/config/site.ts        public config (NEXT_PUBLIC_API_URL)
│   ├── src/hooks/use-health.ts   backend connectivity check
│   ├── src/lib/                  api.ts (typed client), utils.ts (cn)
│   └── src/types/api.ts          HealthResponse, ApiErrorBody
├── backend/                      FastAPI app
│   ├── app/main.py               create_app() factory, CORS, routers
│   ├── app/core/                 config.py, logging.py, exceptions.py
│   ├── app/api/v1/               router.py, endpoints/health.py
│   ├── app/db/                   base.py, session.py (lazy engine)
│   ├── app/schemas/health.py     HealthResponse schema
│   ├── app/models/               empty (Stage 2) + explanatory docstring
│   ├── app/services/             empty (Stage 2) + explanatory docstring
│   ├── app/repositories/         empty (Stage 2) + explanatory docstring
│   ├── app/workers/              placeholder package + README (Celery, Stage 2+)
│   ├── alembic/                  env.py wired to DATABASE_URL + Base.metadata
│   ├── tests/                    test_health.py, test_config.py, conftest.py
│   ├── requirements.txt, requirements-dev.txt, pytest.ini
│   └── .env.example, README.md
├── infrastructure/
│   ├── docker/README.md          reserves the future Judge0 compose file
│   └── configs/README.md         future deployment configs (no secrets)
└── docs/
    ├── ARCHITECTURE.md           implemented vs planned, per section
    ├── DATABASE_DESIGN.md        planned schema (design only, no tables)
    ├── API_DESIGN.md             implemented + planned endpoints
    ├── DEVELOPMENT.md            setup, env vars, Docker, migrations, tests
    └── STAGE-1-ACCEPTANCE-REPORT.md  (this file)
```

**Change from the brief's structure:** none material. The brief's
`infrastructure/docker/` and `infrastructure/configs/` would have
been empty folders; each now contains a README explaining its
purpose instead, so the folders are tracked and self-documenting.

## 2. Technologies and exact versions selected

| Component | Version (verified installed) |
| --- | --- |
| Node.js / npm | 24.22.1 / 10.9.4 |
| Python | 3.12.3 |
| Git | 2.43.0 |
| Next.js | 16.4.6 (App Router, Turbopack) |
| React / React DOM | 19.3.0 |
| Tailwind CSS / @tailwindcss/turbopack | 4.3.3 |
| TypeScript | 5.9.3 (strict: true) |
| ESLint / eslint-config-next | 9.39.5 / 16.4.6 |
| lucide-react | 1.84.0 |
| class-variance-authority / clsx / tailwind-merge | 0.7.1 / 2.1.1 / 3.7.2 |
| @radix-ui/react-slot | 1.5.0 |
| FastAPI | 0.121.0 |
| Uvicorn | 0.38.0 |
| Pydantic / pydantic-settings | 2.12.5 / 2.11.0 |
| SQLAlchemy | 2.0.44 |
| Alembic | 1.17.1 |
| psycopg (+binary) | 3.2.12 |
| pytest / httpx | 9.0.1 / 0.28.1 |
| PostgreSQL (compose) | postgres:16-alpine |
| Redis (compose) | redis:7-alpine |

## 3. Architecture decisions

- **Modular monolith, not microservices/Kubernetes** — one
  deployable backend, one frontend, one database; the brief's
  constraint and the right call for a single-developer codebase.
- **Next.js 16 + Tailwind 4** — Shivam's SignSpeak stack; Tailwind 4
  is CSS-first, so brand tokens live in `globals.css` `@theme`
  (bg `#090B10`, surface `#11151D`, elevated `#171D28`, primary
  `#8B5CF6`, secondary `#38BDF8`, text `#F8FAFC`, muted `#94A3B8`,
  border `#252C38`). Components use token utilities, never hex.
- **FastAPI + SQLAlchemy 2.0 + Alembic** — Shivam's Tavessa stack.
  Application-factory pattern; thin routes → services →
  repositories → models; the last three are empty packages with
  docstrings in Stage 1 so the seams exist without fake logic.
- **No database in Stage 1** — no models exist, so `DATABASE_URL`
  is optional and `/health` honestly reports
  `database: "not-configured"`. Alembic is wired to settings and
  `Base.metadata`; the first migration is a Stage 2 task.
- **Judge0/Celery prepared, not installed** — `REDIS_URL` and
  `JUDGE0_BASE_URL` are settings, `workers/` is a placeholder with
  a README, and the isolation rule (user code only inside Judge0,
  never on the API server) is documented in ARCHITECTURE.md §6 and
  in `docker-compose.yml` comments. No execution service exists
  anywhere in the repo.
- **Secrets** — `SECRET_KEY` has no default; production refuses to
  start without it (tested). No secret is hardcoded anywhere.

## 4. Dependencies installed

- Frontend: `npm install` after `create-next-app` (361 packages),
  plus `lucide-react class-variance-authority clsx tailwind-merge
  @radix-ui/react-slot` (12 packages). Full list in
  `frontend/package.json`.
- Backend: venv `.venv`, `pip install -r requirements-dev.txt`
  (runtime + pytest/httpx). Full list in
  `backend/requirements.txt` / `requirements-dev.txt`.

## 5. Commands to run the project

```bash
# Backend — http://localhost:8000 (docs at /api/docs)
cd bytevanta/backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000

# Frontend — http://localhost:3000
cd bytevanta/frontend
npm install
npm run dev

# Optional local services (needs Docker — see §7)
docker compose --profile dev up -d
```

## 6. Tests actually executed and results

All commands were run in this environment on 1 Dec 2026; nothing
below is claimed without running it.

| Check | Command | Result |
| --- | --- | --- |
| Backend tests | `cd backend && .venv/bin/python -m pytest` | **7 passed** in 0.03s (1 unrelated Starlette DeprecationWarning, see §7) |
| Backend live | `uvicorn app.main:app --port 8000` then `curl localhost:8000/health` | `{"status":"ok","service":"bytevanta-api","version":"0.1.0","database":"not-configured","environment":"development"}` |
| Versioned health | `curl localhost:8000/api/v1/health` | Same JSON, 200 |
| API docs | `curl localhost:8000/api/docs` | HTTP 200 |
| Unknown route | `curl localhost:8000/api/v1/problems` | HTTP 404 `{"detail":"Not Found"}` |
| Alembic | `alembic history` | Empty (no migrations — correct for Stage 1) |
| Alembic guard | `alembic upgrade head` (no DATABASE_URL) | Fails with clear `RuntimeError: DATABASE_URL is not set …` (intentional) |
| Frontend typecheck | `cd frontend && npx tsc --noEmit` | Exit 0, no errors |
| Frontend lint | `npm run lint` | Exit 0, no warnings/errors |
| Frontend build | `npm run build` | Exit 0 — compiled, 4 static pages, route `/` static |
| Frontend dev server | `npm run dev -- --port 3000`, `curl localhost:3000/` | HTTP 200, 22,354 bytes, BYTEVANTA brand + health card present |
| Frontend→backend reachability | `node -e "fetch('http://localhost:8000/health')…"` (same default `NEXT_PUBLIC_API_URL` the frontend uses) | Returned the health JSON above |
| Secret scan | `grep` for `.env` files and `SECRET_KEY=` values; `find` for `.env` | **No `.env` / `.env.local` files; no secret values in the repo** |

One real failure occurred during the build and was fixed, not
hidden: `test_production_with_secret_key_is_accepted` first failed
because pydantic-settings aliases (`SECRET_KEY`) are the population
name, so the field-name kwarg was ignored. Fixed by adding
`populate_by_name=True` to `SettingsConfigDict`; re-ran pytest —
7/7 pass.

## 7. Known issues

1. **Docker not verifiable here.** Docker is not installed in this
   VM, so `docker compose config` / `up` were never run. The
   compose file is validated by inspection only and says so in its
   own header comment. Validate it on a machine with Docker before
   relying on it.
2. **In-browser "Connected" badge not observed.** No browser tool
   exists in this environment, so the HealthStatus badge was not
   seen turning green in a real browser. Evidence in its place:
   the dev server serves the shell (HTTP 200) and the same health
   URL the browser would call returns valid JSON (see §6). Shivam
   should open http://localhost:3000 with the backend running and
   confirm the card reads **Connected**.
3. **npm deprecation warning:** `eslint@9.39.5: This version is no
   longer supported` during install. Non-blocking; ESLint runs clean.
4. **pytest warning (1):** Starlette TestClient
   `DeprecationWarning: The anyio.abc.BlockingPortal alias is
   deprecated`. Non-blocking, upstream.
5. **Local-dev Postgres password in compose:** `docker-compose.yml`
   sets `POSTGRES_PASSWORD: bytevanta` — a well-known local-dev
   default for the optional local container only, never a
   production credential, and the backend never uses it unless
   `DATABASE_URL` is explicitly pointed at it.
6. **`frontend/AGENTS.md`** is the managed block create-next-app /
   Next 16 writes (it says Next 16 differs from training data and
   points at the bundled docs; the relevant upgrade/client-component
   notes were read before writing frontend code). Left as-is per its
   own instruction that `next dev` re-adds it.

## 8. Incomplete tasks

Everything outside Stage 1, by design — nothing below was started:

- Auth / user registration / JWT (Stage 2)
- Problem catalogue, models, migrations, seed data (Stage 2)
- Monaco editor (Stage 3)
- Code execution, Judge0 CE, Celery workers, hidden-test evaluation,
  submission processing (Stage 3)
- User profiles, progress, leaderboards (Stage 4)
- Any deployment (Vercel / backend host / Supabase)
- Git commit — repo is initialised (`git init`) and untracked; the
  first commit is Shivam's to make
- Docker validation of `docker-compose.yml` (see §7.1)

## 9. Confirmation: no paid service or API introduced

Confirmed. Everything is free and open-source: Next.js, React,
Tailwind, FastAPI, SQLAlchemy, Alembic, PostgreSQL, Redis, Judge0 CE
(planned, self-hosted). No paid API key, subscription, proprietary
execution service or mock execution result exists in the repo. The
only external services named are free tiers (Vercel, Supabase Free,
Render free tier as a reference) and none is connected or required
in Stage 1.

## 10. Recommended next stage — Stage 2 (scope only, not started)

**Stage 2: Auth + Problem Catalogue + Database.**

1. First models + migration: `users`, `problems`,
   `problem_topics`, `test_cases` (per `docs/DATABASE_DESIGN.md`);
   `alembic upgrade head` against Supabase Free or local Postgres.
2. Auth: register/login/JWT (`SECRET_KEY`-signed), `GET /auth/me`,
   password hashing; frontend sign-in/sign-up pages.
3. Problem catalogue: seed the 20 original problems from the
   blueprint, `GET /problems` (difficulty/topic/search, paginated)
   and `GET /problems/{slug}` (hidden cases never returned).
4. Frontend: problem list + detail pages reusing the Stage 1
   tokens, Button/Badge/Card and API client.
5. Validation: pytest for auth + problems, `alembic current`
   against a real database, frontend build/lint/typecheck green.

Do **not** start execution/Judge0 in Stage 2 — that is Stage 3.
