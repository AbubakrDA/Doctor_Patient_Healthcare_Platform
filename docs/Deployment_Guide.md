# Deployment Guide

## Local development
- Copy `.env.example` to `.env` and fill values (required: `SECRET_KEY`, `DATABASE_URL`, `REDIS_URL`).
- If Docker available: `docker compose up --build` (starts PostgreSQL, Redis, backend, frontend).
- Without Docker: run PostgreSQL and Redis locally, set `DATABASE_URL`/`REDIS_URL` accordingly.
- Run backend: `cd backend && uvicorn app.main:app --reload`
- Run frontend: `cd frontend && npm run dev`

## Environments
- `development`: local, `.env` with dev settings.
- `staging`: cloud, `.env` with staging credentials, `APP_ENV=staging`.
- `production`: cloud SaaS, `APP_ENV=production`, strong `SECRET_KEY`, TLS terminated at load balancer.
- `on-premises`: customer-hosted PostgreSQL/Redis; use `STORAGE_PROVIDER=local` and `LOCAL_STORAGE_PATH`.

## Configuration
All via environment variables (see `.env.example`). Secrets must come from a secrets manager in production; do not commit `.env`.

## Migrations
Run `alembic upgrade head` against the target database before starting the application.

## On-premises notes
- Use `STORAGE_PROVIDER=local` with a persistent volume for `LOCAL_STORAGE_PATH`.
- Ensure PostgreSQL and Redis are reachable on the configured hosts.
- Backup/restore: use `pg_dump`/`pg_restore` for PostgreSQL; Redis RDB/AOF.

## Docker Compose (provided)
- `postgres:16` with health check.
- `redis:7` with health check.
- `backend` builds from `backend/Dockerfile`, depends on postgres/redis.
- `frontend` builds from `frontend/Dockerfile`, maps port 5173.
- `celery-worker` (placeholder) depends on redis; exclude until Celery app is implemented.

## Frontend production
`npm run build` outputs to `frontend/dist/`. Serve via a static file server or CDN behind TLS.
