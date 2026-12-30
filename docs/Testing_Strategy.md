# Testing Strategy

## Backend (Python)
- Unit tests: domain rules, state transitions, validation, calculations.
- Integration tests: database transactions, tenant isolation, authentication, RBAC, audit logging, rate limiting.
- End-to-end: registration, login, token validation, tenant-scoped CRUD, cross-tenant access rejection.
- Concurrency: not yet covered (planned for later phases).
- Security: duplicate registration, invalid credentials, expired/invalid tokens, inactive user, cross-tenant access, insufficient permissions, inactive membership, unauthorized audit-log access.
- Operational: retry, backup/restore not yet covered.

## Frontend (TypeScript/React)
- Type checking: `npm run build` (includes `tsc`).
- Production build verification.
- No unit/e2e test framework configured yet (planned: Vitest, Playwright).

## CI (GitHub Actions)
- Backend: spins up PostgreSQL 16 service, installs dependencies, runs Alembic migrations, runs `pytest -q`.
- Frontend: installs Node 22, `npm ci`, `npm run build`.

## Test Commands
- Backend tests: `cd backend && python -m pytest -q`
- Backend type/import check: `cd backend && python -c "import app.main"`
- Frontend typecheck/build: `cd frontend && npm run build`
- Frontend dev: `cd frontend && npm run dev`

## Migrations
- Create: `cd backend && python -m alembic revision --autogenerate -m "message"`
- Apply: `cd backend && python -m alembic upgrade head`
