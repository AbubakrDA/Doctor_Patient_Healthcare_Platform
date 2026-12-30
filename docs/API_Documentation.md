# API Documentation (OpenAPI 3.0 / FastAPI auto-generated)

## Base URL
`http://localhost:8000/api/v1`

Authentication
- `POST /auth/register` — register new tenant owner (creates tenant/clinic/branch).
- `POST /auth/login` — obtain JWT access token.
- `GET /auth/me` — return current user info.

Tenant endpoints
- `GET /tenants/me` — return current user's tenant.
- `GET /tenants/{tenant_id}/clinics` — list clinics in tenant.
- `POST /tenants/{tenant_id}/clinics` — create clinic.
- `GET /tenants/{tenant_id}/branches` — list branches.
- `POST /tenants/{tenant_id}/branches` — create branch.

Audit
- `GET /audit/{tenant_id}/events` — list audit events (permission required).

Protected by JWT bearer token obtained from `/auth/login`. All endpoints enforce tenant isolation; users from one tenant cannot access another tenant's resources.

## Error handling
- `400` validation error.
- `401` invalid/missing token.
- `403` permission denied / cross-tenant access.
- `404` not found.
- `409` duplicate email.
- `429` rate limit exceeded.
