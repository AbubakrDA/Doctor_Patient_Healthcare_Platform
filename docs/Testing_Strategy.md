# Testing Strategy

- Unit: domain rules, state transitions, validation, calculations.
- Integration: DB transactions, tenant isolation, webhooks, provider adapters, notifications.
- E2E: registration, booking, payment, consultation, document review, report access.
- Concurrency: no double booking; no duplicate payment posting.
- Security: IDOR, broken access control, cross-tenant, injection, malicious uploads, session security, secrets exposure.
- AI (future): hallucination, prompt injection, tool misuse, privacy leakage, refusal/escalation.
- Operational: retries, provider outages, duplicate webhooks, queue recovery, backup/restore.
- UI: accessibility, Arabic RTL, English LTR, mobile PWA, browser compatibility.

Test commands to be defined in Phase 1 and recorded here.
