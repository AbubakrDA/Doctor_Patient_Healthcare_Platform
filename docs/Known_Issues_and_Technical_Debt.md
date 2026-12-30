# Known Issues and Technical Debt

- Docker not installed in the current development environment; local `docker compose` cannot run until Docker is available or services are installed natively.
- PostgreSQL and Redis not installed locally; backend integration tests against real services are blocked until provisioned.
- npm global directory missing (`%APPDATA%\npm`); create if global tooling needed.
- Frontend and backend application code not yet implemented.
- Payment provider sandbox credentials not available; adapters remain placeholders.
- Video provider not selected.
- Regulatory/compliance review not performed.
