# Doctor–Patient Healthcare Management Platform

Multi-tenant healthcare management platform for individual doctors, clinics and medical centres. Initial market: Egypt. Supports Cloud SaaS and on-premises deployment. React + Vite + TypeScript frontend, FastAPI + PostgreSQL backend.

## Quick start

1. Copy `.env.example` to `.env` and fill values.
2. Run `docker compose up --build` (requires Docker).
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API docs: http://localhost:8000/docs
3. Or run services locally:
   - Start PostgreSQL and Redis.
   - `cd backend && uvicorn app.main:app --reload`
   - `cd frontend && npm run dev`

## Test commands
- Backend tests: `cd backend && python -m pytest -q`
- Backend import check: `cd backend && python -c "import app.main"`
- Frontend build: `cd frontend && npm run build`

## Phase status
**Phase 1 — Foundation** ✅ completed, verified and pushed to `main` with CI workflow.

See `docs/Development_Progress_Report.md` for details.

## Documentation
- `docs/PRD.md` — Product Requirements Document (summary of master spec).
- `docs/System_Architecture.md` — Modular monolith domains, data flow, multi-tenancy.
- `docs/Database_Schema.md` — Entity inventory and migration approach.
- `docs/Security_Architecture.md` — Deterministic controls and future AI boundaries.
- `docs/Payment_Integration_Guide.md` — Provider abstraction, Fawry/Paymob evaluation.
- `docs/AI_Agent_Architecture.md` — Multi-agent design behind internal abstraction.
- `docs/Deployment_Guide.md` — Local, staging, production, on-prem.
- `docs/Testing_Strategy.md` — Unit, integration, CI.
- `docs/Development_Progress_Report.md` — Current state and limitations.
- `docs/Known_Issues_and_Technical_Debt.md` — Open issues.
