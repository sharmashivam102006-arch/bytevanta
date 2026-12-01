# BYTEVANTA backend

FastAPI + SQLAlchemy 2.0 + Alembic. Stage 1: foundation only — no auth,
no problems, no execution.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env   # then fill in real values; never commit .env
uvicorn app.main:app --reload --port 8000
```

## Test

```bash
pytest
```

## Endpoints (Stage 1)

| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | Service health |
| GET | `/api/v1/health` | Versioned health check |

Interactive docs: http://localhost:8000/api/docs
