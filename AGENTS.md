# Agent Instructions

## Test commands
- Backend tests: `cd backend && python -m pytest -q`
- Backend type/import check: `cd backend && python -c "import app.main"`
- Frontend typecheck/build: `cd frontend && npm run build`
- Frontend dev: `cd frontend && npm run dev`

## Migrations
- Create: `cd backend && python -m alembic revision --autogenerate -m "message"`
- Apply: `cd backend && python -m alembic upgrade head`

## Environment
- Copy `.env.example` to `.env`.
- Backend uses `DATABASE_URL`; tests use SQLite file `test_healthcare.db` (removed after run).
