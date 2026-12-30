# System Architecture

## Style
Modular monolith with clearly separated business domains and well-defined service boundaries. Components may be extracted later if scaling demands.

## Backend domains (packages under `backend/app/domains/`)
- identity (auth, users, sessions, MFA)
- tenants (tenants, clinics, branches, subscriptions)
- patients (profiles, history, guardians, consent)
- clinical (consultations, notes, diagnoses, medications, prescriptions)
- documents (upload, scan sessions, versions, review, malware scanning hooks)
- appointments (types, schedules, availability, bookings, holds, queue, follow-ups)
- communications (threads, messages, notifications, templates, delivery)
- billing (invoices, payment intents, transactions, refunds, ledger, reconciliation)
- finance (expenses, compensation rules, reports)
- analytics (KPIs, aggregations)
- reporting (report definitions, generation, exports, sharing)
- integrations (payment, WhatsApp, email, SMS, push, video, storage)
- audit (audit events, security incidents)
- ai_platform (future: orchestrator, agents, tools, approvals) — interfaces only in v1

## Frontend
React + Vite + TypeScript. Feature-based modules under `frontend/src/features/`. Shared design system under `frontend/src/components/ui`. Routing via React Router. Server state via TanStack Query. Forms via React Hook Form + Zod.

## Cross-cutting
- Tenant context middleware resolves tenant/clinic/branch from auth + headers.
- RBAC + relationship checks in service layer, not only frontend.
- Audit events emitted from domain services.
- Background jobs via Celery for notifications, reports, document processing, reminders.
- File storage via `StorageAdapter` interface (S3 + local).
- Payment via `PaymentProvider` interface.

## Data flow
Client (React) -> FastAPI (Pydantic) -> Domain services -> SQLAlchemy (PostgreSQL). Async heavy work -> Celery (Redis). Files -> Storage adapter. External providers -> adapter layer + webhooks.

## Multi-tenancy
Shared database with `tenant_id` on all tenant-scoped tables; row-level filtering in repository layer; composite indexes; foreign keys scoped within tenant. Platform admin tables separate.

## Deployment
Docker Compose for local dev. Cloud SaaS and on-prem profiles via env. On-prem may use local storage adapter and local DB.
