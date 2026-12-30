# Product Requirements Document (PRD)

Source of truth: `Doctor_Patient_Healthcare_Platform_Master_Specification_and_LLM_Prompts.docx` (Master version 1.0, 30 December 2026). This file is a working summary; the Word document remains authoritative.

## Product
Multi-tenant healthcare management platform for individual doctors, clinics and medical centres. Initial market Egypt; international expansion. Cloud SaaS + on-premises + hybrid-ready.

## Core modules
1. Patient Management
2. Consultation & Visit Management
3. Clinical Records & Medical Documents (upload + camera scan)
4. Diagnosis & Medication Management
5. Appointments & Follow-ups
6. Online Consultations & Video Meetings
7. Communication & Notifications
8. Payments & Billing
9. Expenses & Financial Management
10. Dashboards & Clinical Analytics
11. Reporting & Exports
12. Doctor/Clinic/Branch/Staff Management
13. Patient & Guardian Portal
14. Administration, Security & Subscriptions
15. Future AI Assistance & Multi-Agent System

## Approved stack
Frontend: React + Vite + TypeScript; Tailwind CSS; shadcn/ui; React Router; TanStack Query; React Hook Form; Zod; ECharts/Recharts; FullCalendar.
Backend: Python + FastAPI; PostgreSQL; SQLAlchemy; Alembic; Celery; Redis.
Infra: Docker Compose; S3-compatible storage abstraction; local/on-prem adapter; env config; CI-ready.

## Key decisions
- Modular monolith first; no microservices initially.
- Multi-tenant with strict data isolation.
- PWA first; React Native later.
- Video via existing provider abstraction.
- Payments: Egyptian gateways first (Fawry Accept, Paymob), provider-independent adapters; clinic-owned merchant accounts initially.
- AI excluded from first release; AI-ready APIs and controls.
- Clinical authority remains with qualified clinicians.
- Arabic/English, RTL/LTR from foundation.

## Out of scope for initial release
Autonomous AI features; marketplace payment split settlement; React Native; built-in video stack; non-Egyptian gateways beyond evaluation.
