# BYTEVANTA

**Code. Judge. Grow.**

BYTEVANTA is an online coding and algorithm practice platform inspired
by the functionality of LeetCode. Developers solve algorithmic
problems in an in-browser editor, execute programs against test
cases, submit solutions for hidden-test evaluation, and track their
programming progress.

> **Status: Stage 3B — Self-hosted Judge0 CE Infrastructure (prepared, not running).**
> Judge0 CE v1.13.1 infrastructure is ready on disk: dedicated
> Compose file, hardened config, backend settings, connection check
> and a 3-language allowlist — all statically validated. No Judge0
> container has been started (Docker is not installed in the build
> VM, and the VM is ~1.3 GiB short of the RAM Judge0 needs), so
> execution is explicitly NOT VERIFIED. Run/Submit are still
> disabled; there is no submission API yet — that is Stage 3C.
> Backend: 68 passing tests. See
> [docs/STAGE-3B-ACCEPTANCE-REPORT.md](docs/STAGE-3B-ACCEPTANCE-REPORT.md)
> for Stage 3B; earlier reports are in `docs/`.

## Product vision

- LeetCode-style function-based problem solving (planned).
- Monaco code editor (done, Stage 3A).
- C++17 and Python 3 initially (planned).
- Automated code execution against test cases (planned).
- Hidden test-case evaluation with verdicts (planned).
- Submission history, user profiles and progress tracking (planned).
- Problem difficulty and topic filtering (planned).
- Competitive programming features in the future (planned).

## Technology stack

| Layer | Choice |
| --- | --- |
| Frontend | Next.js 16 (App Router), React 19, TypeScript (strict), Tailwind CSS 4, shadcn/ui-style components, Lucide icons |
| Backend | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic |
| Database | PostgreSQL (Supabase Free for hosted dev, or local PostgreSQL) |
| Background jobs | Redis + Celery (planned, for BYTEVANTA-side async work; NOT required for Judge0 — it has its own queue) |
| Execution | Self-hosted Judge0 Community Edition v1.13.1 (infrastructure prepared, Stage 3B; not running — needs a Docker host) |
| Testing | pytest (backend), TypeScript + ESLint (frontend) |
| Deployment | Vercel (frontend), free-tier backend hosting, local Docker for execution infra |

Everything is free and open-source. No paid API or subscription is
used anywhere in this project.

## Repository structure

```
BYTEVANTA/
├── frontend/            Next.js app (shell + health check only, Stage 1)
│   └── src/
│       ├── app/         App Router routes
│       ├── components/  ui/ (shadcn-style), layout/, shared/
│       ├── lib/         utils (cn), typed API client
│       ├── hooks/       useHealth
│       ├── types/       API types
│       └── config/      public site config
├── backend/             FastAPI app
│   └── app/
│       ├── api/v1/      versioned routes (health, auth, problems)
│       ├── core/        settings, logging, exception handling, security
│       ├── db/          engine, session, declarative base, seed data
│       ├── models/      User, Problem, Topic, TestCase
│       ├── schemas/     Pydantic schemas (health, auth, problem)
│       ├── services/    auth + problem logic (routes stay thin)
│       ├── repositories/DB queries (users, problems)
│       └── workers/     placeholder + README (Celery, Stage 2+)
├── infrastructure/
│   ├── docker/          Judge0 CE compose file + config (Stage 3B)
│   └── configs/         future deployment configs (no secrets)
├── docs/                architecture, database, API, development guides
├── .env.example         every variable, documented, placeholders only
├── .gitignore
└── docker-compose.yml   optional local PostgreSQL + Redis (dev profile)
```

## Local installation

Prerequisites: Node.js 20+ (tested with 24), npm, Python 3.12,
Docker (optional for local PostgreSQL/Redis; required to run
Judge0 — see `docs/JUDGE0_SETUP.md`).

```bash
git clone <repo-url> bytevanta
cd bytevanta

# Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env            # fill in real values; never commit .env

# Frontend (new terminal)
cd frontend
npm install
cp .env.example .env.local      # optional; defaults point at localhost:8000
```

## Environment configuration

All configuration is via environment variables — see
[.env.example](.env.example), [backend/.env.example](backend/.env.example)
and [frontend/.env.example](frontend/.env.example). The variables are
`DATABASE_URL`, `REDIS_URL`, `SECRET_KEY`, `FRONTEND_URL`,
`BACKEND_URL`, `JUDGE0_BASE_URL` and `NEXT_PUBLIC_API_URL`. No real
credentials exist in this repo; `SECRET_KEY` is required in
production and the backend refuses to start without it.

## Development commands

```bash
# Backend (from backend/, venv active)
uvicorn app.main:app --reload --port 8000
# → http://localhost:8000/health, docs at /api/docs

# Frontend (from frontend/)
npm run dev          # → http://localhost:3000
npm run build        # production build
npm run lint         # ESLint
npx tsc --noEmit     # TypeScript check

# Optional local services (needs Docker)
docker compose --profile dev up -d
```

## Testing

```bash
cd backend && pytest            # 68 tests: health, config, auth, problems, DB/migration/seed, Judge0 prep
cd frontend && npm run lint && npx tsc --noEmit && npm run build
```

Full results: [docs/STAGE-1-ACCEPTANCE-REPORT.md](docs/STAGE-1-ACCEPTANCE-REPORT.md).

## Planned development roadmap

- **Stage 1 (done)** — Foundation: monorepo, brand tokens, FastAPI +
  Next.js shells, health checks, docs. No product features.
- **Stage 2 (done)** — Auth + problem catalogue: users, Argon2id
  password hashing, JWT auth via HttpOnly cookie, problem
  list/detail APIs, PostgreSQL migration, 20 seeded problems.
- **Stage 3A (done)** — Monaco editor + problem-solving workspace:
  editor, per-language drafts, starter templates, custom input,
  Run/Submit disabled (no execution yet).
- **Stage 3B (done)** — Judge0 CE infrastructure: pinned v1.13.1
  Compose file, hardened config, backend settings, connection
  check, language allowlist. Prepared only — no container started,
  execution NOT VERIFIED (needs a Docker host).
- **Stage 3C (not started)** — Submission API, hidden-test
  evaluation, run/submit flow, verdicts.
- **Stage 4** — Profiles & progress: submission history, stats,
  streaks, filtering, leaderboards.
- **Later** — Contests, discussions, company tags, daily challenge.

Stage 3C is **not** started. Each stage is approved separately.
