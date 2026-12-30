# Known Issues and Technical Debt

- Docker not installed in the current development environment; `docker compose` cannot run until Docker is available.
- PostgreSQL and Redis not installed locally; Phase 1 verification uses `pgserver` for temporary PostgreSQL during tests; Redis omitted (Celery worker excluded from Compose until implemented).
- `npm` global directory missing (`%APPDATA%\npm`); not blocking for project-local dependencies.
- Frontend production build is large (~415 kB JS); tree-shaking and code-splitting can reduce size.
- In-memory rate limiter is per-process; production requires Redis-backed limiter.
- Token storage on frontend uses `localStorage` (documented XSS/CSRF implications); consider httpOnly cookies with CSRF protection.
- Refresh tokens removed; future token rotation/revocation will need a DB-backed store.
- MFA (TOTP) not implemented.
- Platform admin boundaries not fully fleshed out.
- No static analysis/lint in CI (ruff, mypy) yet; only pytest and TypeScript build.
- `verify_phase1.py` uses `pgserver` which may not be available in all CI environments; CI uses PostgreSQL service directly.
