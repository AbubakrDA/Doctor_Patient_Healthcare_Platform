# Deployment Guide

## Local development
`docker compose up --build` (requires Docker; not present in current dev environment — see Known Issues).

## Environments
- development (local)
- staging (cloud)
- production (cloud SaaS)
- on-premises (customer-hosted)

## Configuration
All via environment variables (`.env.example`). Secrets in secrets manager in production.

## On-premises
Use local storage adapter and customer-managed PostgreSQL/Redis. Provide backup/restore scripts.

## CI/CD (planned)
Lint, typecheck, tests, migration checks, security scans, Docker build, deploy.
