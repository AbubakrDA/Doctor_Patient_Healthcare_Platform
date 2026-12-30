# Security Architecture

## Deterministic controls (v1, no AI dependency)
- Auth: password hashing (argon2/bcrypt), MFA options, session lifecycle, secure cookies, account recovery.
- RBAC + relationship checks (patient-provider, guardian, branch, tenant).
- Tenant isolation enforced in backend services and DB access patterns.
- TLS in transit; encryption at rest for sensitive columns/files; key management via env/secrets manager.
- Input validation (Pydantic), output encoding, secure headers, CSRF where applicable, rate limiting.
- File upload validation, size limits, type verification, malware scanning hooks, quarantine.
- Audit trails for sensitive reads/writes/exports/sharing/permissions/financial/admin actions.
- Backups, restore testing, retention, incident response.

## AI (future)
Security Agent analyses telemetry; enforcement remains deterministic. Kill switch and cost limits for agents.

## Payment security
Webhook signature verification; server-to-server status checks; no PAN/CVV storage; idempotency.

## Data sharing
Patient reports via authenticated expiring links. Guardian access requires verified relationship + consent.
