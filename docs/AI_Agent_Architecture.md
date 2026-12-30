# AI Agent Architecture

## Principle
Core workflows are deterministic and do not depend on AI. Agents introduced progressively after identity, tenant isolation, RBAC, audit and domain APIs are stable and tested.

## Orchestration
LangGraph or equivalent behind an internal abstraction (`ai_platform/orchestrator.py`). Swappable.

## Agents
Patient Administration, Appointment & Booking, Communication/Auto-Reply, Notification, Document Intelligence, Reporting, Report Delivery, Payment, Financial Assistant, Meeting Assistant, Security, Guardian/Supervision, AI Orchestrator.

## Tool design
- No direct unrestricted DB access.
- Service identities with tenant scope, purpose, allowed tools, data minimisation.
- All writes via authenticated backend APIs with validation, authorisation, audit.
- Sensitive actions require human confirmation/approval.
- Tool outputs treated as untrusted data; prompt-injection resistance.
- Bounded retries, timeouts, rate limits, token/cost limits, trace IDs, kill switch.
- Record agent identity, model/version, prompt version, tool calls, inputs/outputs (privacy-aware), approvals, outcome.

## Security Agent
Complements deterministic enforcement; does not replace it.
