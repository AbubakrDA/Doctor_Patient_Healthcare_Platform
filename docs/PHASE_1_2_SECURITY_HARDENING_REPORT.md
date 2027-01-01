# Phase 1.2 Security Hardening and Deployment Readiness Report

## Executive Summary
Phase 1.2 hardens the Phase 1.1 foundation for secure multi-instance deployment by adding distributed Redis-backed rate limiting (with fail-closed behavior), migrating frontend/backend authentication to HttpOnly cookies with double-submit CSRF protection, fixing registration transaction atomicity, and hardening Docker configurations.

## Original Vulnerabilities & Weaknesses
1. **In-memory per-process rate limiting**: `RateLimiter` stored buckets in process memory, allowing bypass across multiple workers/replicas and unbounded key growth.
2. **`localStorage` JWT storage**: Vulnerable to XSS token theft; frontend also lacked `401` session-expiry handling and login/register error display.
3. **Non-atomic registration commits**: `ensure_permissions` and `seed_default_roles` committed mid-transaction before `User` creation, leaving orphaned `Tenant`/`Clinic`/`Branch`/`Role` rows on duplicate email (`409`).
4. **Development-oriented Docker configs**: `frontend/Dockerfile` ran `npm run dev`, `backend/Dockerfile` ran as `root` without a healthcheck, and `docker-compose.yml` hardcoded `CORS_ORIGINS` and lacked persistent Redis storage.

## Changes Implemented
- **Distributed Rate Limiting** (`backend/app/core/rate_limit.py`, `backend/app/core/config.py`, `backend/app/api/v1/auth.py`):
  - Added configurable `RATE_LIMIT_BACKEND` (`memory` for dev/test, `redis` for distributed production) and `RATE_LIMIT_FAIL_CLOSED` (default `True`).
  - Uses Redis `INCR` + `EXPIRE` (`nx=True`) pipeline; returns `503 Service Unavailable` when Redis is unreachable and `fail_closed=True`.
  - Applied configurable limits to both `/api/v1/auth/login` and `/api/v1/auth/register`.
- **HttpOnly Cookie Auth & CSRF Protection** (`backend/app/core/dependencies.py`, `backend/app/api/v1/auth.py`, `backend/app/main.py`, `frontend/src/`):
  - `/auth/login` and `/auth/register` set `access_token` (`HttpOnly`, `SameSite`, `Secure` configurable) and `csrf_token` cookies while preserving `TokenResponse` for backward-compatible Bearer API clients.
  - Added `POST /auth/logout` to clear auth and CSRF cookies.
  - Added CSRF middleware validating `X-CSRF-Token` against `csrf_token` cookie on state-changing cookie-authenticated requests.
  - Updated frontend (`api.ts`, `AuthContext.tsx`, `App.tsx`, `Login.tsx`, `Register.tsx`, `Dashboard.tsx`) to use `credentials: "include"`, send `X-CSRF-Token`, remove `localStorage` JWT storage, handle `401`/`403`, and display form errors.
- **Registration Atomicity** (`backend/app/services/auth_service.py`):
  - Replaced intermediate `db.commit()` calls in `ensure_permissions` and `seed_default_roles` with `db.flush()` so `register_tenant_owner` executes as a single atomic transaction.
- **Container Hardening** (`backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`):
  - `backend/Dockerfile`: Added non-root `appuser` and `HEALTHCHECK`.
  - `frontend/Dockerfile`: Multi-stage build (`node:22-alpine` builder -> `nginx:1.27-alpine` production with SPA fallback).
  - `docker-compose.yml`: Added `redis_data` persistent volume (`--appendonly yes`), parameterized `CORS_ORIGINS` and `RATE_LIMIT_BACKEND`, and targeted `builder` for local dev hot-reload.

## Security Architecture Decisions: MFA & Refresh-Token Strategy (Deferred to Phase 1.3 / Phase 2)
- **MFA**: `User.mfa_secret` column is already present in the schema. Recommended implementation: TOTP (RFC 6238) with encrypted secret at rest, recovery codes, and a short-lived `mfa_pending` challenge token before issuing full session cookies.
- **Refresh-Token Rotation & Revocation**: Short-lived access tokens (15–30 min) paired with opaque, hashed refresh tokens stored in a `user_sessions` table (`id`, `user_id`, `token_hash`, `device_info`, `ip_address`, `expires_at`, `revoked_at`).
  - **Rotation**: Each refresh issues a new refresh token and revokes the previous one; reuse of a revoked token triggers family-wide revocation (compromised-session handling).
  - **Device Management & Logout**: Individual device logout revokes a single `user_sessions` row; "logout all devices" revokes all active rows for `user_id`.

## Tests & Verification
- `cd backend && python -m pytest -q`: **21 passed** (16 existing + 5 new Phase 1.2 security/regression tests in `tests/test_phase1_2_security.py`).
- `cd frontend && npm run build`: **`tsc && vite build` succeeded**.
- **Not executed locally**: Live Redis server integration, Docker build/runtime (`docker` unavailable), and remote GitHub Actions CI.

## Remaining Security Risks & Deferred Improvements
- Redis server and Docker runtime must be verified in a Docker-capable environment or CI.
- `CORS_ORIGINS` and `COOKIE_SECURE=true` must be enforced in production deployment manifests.
- MFA (TOTP) and DB-backed refresh-token rotation/revocation remain deferred per the strategy above.
