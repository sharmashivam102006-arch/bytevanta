# BYTEVANTA — Development Guide

## 1. Prerequisites

| Tool | Version used in Stage 1 |
| --- | --- |
| Node.js / npm | 24.22.1 / 10.9.4 |
| Python | 3.12.3 |
| Git | 2.43.0 |
| Docker | optional for the app stack, **required for Judge0** — **not installed in the build VM**; see §5 and `docs/JUDGE0_SETUP.md` |

## 2. First-time setup

```bash
# Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env

# Frontend
cd ../frontend
npm install
cp .env.example .env.local   # optional; defaults work locally
```

## 3. Running locally

```bash
# Terminal 1 — backend on http://localhost:8000
cd backend && source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Terminal 2 — frontend on http://localhost:3000
cd frontend
npm run dev
```

Open http://localhost:3000 — the shell shows a **Backend
connection** card. With the backend running it reads **Connected**;
without it, it honestly reports **Backend unavailable**.

## 4. Environment variables

| Variable | Where | Required? | Notes |
| --- | --- | --- | --- |
| `ENVIRONMENT` | backend | No (default `development`) | `development` / `staging` / `production` |
| `SECRET_KEY` | backend | Production only | Backend refuses to start in production without it |
| `DATABASE_URL` | backend | Stage 2+ | PostgreSQL URL. Required from Stage 2 — the app 503s DB endpoints and Alembic refuses to run without it |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | backend | No (default `60`) | JWT/cookie lifetime in minutes |
| `JWT_ALGORITHM` | backend | No (default `HS256`) | JWT signing algorithm |
| `REDIS_URL` | backend | Stage 3+ | Celery broker for BYTEVANTA-side async work; unused in Stage 2. Note: Judge0 has its own internal Redis queue — Celery is NOT required to talk to Judge0 (see `docs/ARCHITECTURE.md` §5) |
| `FRONTEND_URL` | backend | No (default `http://localhost:3000`) | CORS origin |
| `BACKEND_URL` | backend | No | Canonical backend URL |
| `JUDGE0_BASE_URL` | backend | Stage 3B+ | Self-hosted Judge0 CE API, e.g. `http://127.0.0.1:2358`. Empty until Judge0 runs — the backend then reports Judge0 as unavailable. Backend-only: never expose to the browser |
| `JUDGE0_AUTH_TOKEN` | backend | Stage 3B+ | Must match `AUTHN_TOKEN` in Judge0's `judge0.conf`; sent as the `X-Auth-Token` header. Never commit a real value |
| `JUDGE0_TIMEOUT_SECONDS` | backend | No (default `5`) | Socket timeout for backend → Judge0 calls |
| `NEXT_PUBLIC_API_URL` | frontend | No (default `http://localhost:8000`) | Public; never a secret |

Never commit `.env` or `.env.local` — `.gitignore` excludes them.
Only `.env.example` files (placeholders) are committed.

## 5. Docker (optional, local services only)

```bash
docker compose --profile dev up -d   # PostgreSQL + Redis
docker compose --profile dev down
```

`docker compose config` was **not** run during Stage 1 because
Docker is not installed in the build VM — validate it on a machine
with Docker before relying on it (recorded in the acceptance
report). With local Postgres running, set
`DATABASE_URL=postgresql+psycopg://bytevanta:bytevanta@localhost:5432/bytevanta`
in `backend/.env`.

Local PostgreSQL without Docker (verified 2026-12-01 in the build
VM): `apt-get install -y postgresql` gives PostgreSQL 16
(`pg_ctlcluster 16 main start`, socket `/var/run/postgresql`, port
5432). A faster fallback that needs no apt is `pip install
pgserver` — an embedded PostgreSQL 16.2 that runs from
`/tmp/pgserver_data` (socket only, no TCP). Both were used to verify
the Stage 2 migration and seed.

There is deliberately no execution service in compose. User code
must eventually run in an isolated Judge0 environment, separate
from the application backend — see `docs/ARCHITECTURE.md` §6.

### Judge0 CE (Stage 3B — separate Compose file)

Judge0 lives in its own Compose file, not in the root one:

```bash
cd infrastructure/docker
cp judge0.conf.example judge0.conf   # then replace every CHANGE_ME_* secret
docker compose -f docker-compose.judge0.yml up -d db redis
sleep 10
docker compose -f docker-compose.judge0.yml up -d
curl -s http://127.0.0.1:2358/about  # expect {"version":"1.13.1", ...}
docker compose -f docker-compose.judge0.yml down
```

Full guide: `docs/JUDGE0_SETUP.md` (architecture, Docker install
steps + consequences, env vars, health checks, language IDs,
resources, security model, troubleshooting). **Not runnable in
this VM** — Docker is not installed here and the VM is ~1.3 GiB
short of the RAM Judge0 needs anyway. The Compose file and config
are validated by static checks only (see the Stage 3B acceptance
report); run them on a Docker host before relying on them.

## 6. Database migrations

```bash
cd backend && source .venv/bin/activate
alembic revision --autogenerate -m "add users table"  # new change
alembic upgrade head
alembic current    # verify the applied revision
alembic downgrade -1 && alembic upgrade head  # rollback test
```

Stage 2 revision: `f864db2d1af2` ("stage2 users problems topics
test_cases") — users, problems, topics, problem_topics,
test_cases. Without `DATABASE_URL`, Alembic fails with a clear
message telling you to set it — that is intentional, not a bug.

Seed the catalogue (only after migrations succeed):

```bash
cd backend && source .venv/bin/activate
python -m app.db.seed   # 20 problems, 10 topics, 129 test cases
```

The seed is idempotent — running it twice creates zero duplicates
(upsert by slug; test cases deleted and recreated per problem).
Never seed before migrations succeed; never re-seed after manual
edits to a problem — edit `app/db/seed_data.py` instead.

## 7. Tests and checks

```bash
# Backend — 68 tests (health, config, auth, problems, DB/migration/seed,
# plus 19 Judge0 tests: allowlist, settings, connection check, frontend guard)
cd backend && pytest
```

Backend tests run against an isolated test database: the real
PostgreSQL when `BYTEVANTA_TEST_DATABASE_URL` is set (e.g.
`postgresql+psycopg://root@/bytevanta_test?host=/var/run/postgresql`),
otherwise a temp SQLite file per session. Either way the test
database is separate from any dev database; tables are created
fresh per session and every row is deleted after each test. The
migration round-trip test uses its own throwaway SQLite file and
never touches the test database.

All were run and passed during Stage 2 — see the acceptance
report for exact outputs.

```bash
# Frontend
cd frontend
npm run lint        # ESLint
npx tsc --noEmit    # TypeScript strict check
npm run build       # production build (also runs type checking)
```

All four were run and passed during Stage 1 — see the acceptance
report for exact outputs.

## 8. Project conventions

- **Monorepo, modular monolith.** Frontend in `frontend/`,
  backend in `backend/`, shared docs in `docs/`.
- **No Stage 2 work in Stage 1 branches.** One stage at a time;
  each stage is approved before the next starts.
- **Beginner-maintainable:** small modules, one job per file,
  comments that explain *why*, not *what*.
- **No secrets in code, no fake data presented as real.** A
  missing service reports itself as missing.
- **shadcn/ui:** new UI components go in
  `frontend/src/components/ui/` following the existing
  `button.tsx` / `badge.tsx` / `card.tsx` pattern.
