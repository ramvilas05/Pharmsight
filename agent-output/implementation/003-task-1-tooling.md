---
ID: 003
Origin: 003
UUID: 8bc4f3dd
Status: Implemented
Plan Reference: agent-output/planning/003-milestone-1-foundation.md
---

# Implementation 003: Milestone 1 Task 1

## Milestone 1 Remaining Tasks

### Task 2: Configuration and startup validation

- Added required Pydantic Settings fields for database, JWT, issuer, expiry, and demo passwords.
- Added secret-safe `SecretStr` handling.
- Added `/api/health` and `/api/ready`.
- `/api/ready` verifies PostgreSQL connectivity and pgvector extension availability.
- Status: Complete.

### Task 3: Domain contracts and migrations

- Added SQLAlchemy models for Tenant, Role, User, Document, Chunk, Embedding, SalesRecord, IngestionJob, and Conversation.
- Added Alembic environment and the `001_foundation` migration.
- Vector storage uses `VECTOR(1536)` for the later OpenAI-compatible embedding contract.
- Status: Complete.

### Task 4: Database dependencies and tenant repositories

- Added FastAPI database-session dependency.
- Added Tenant, User, Document, and Sales repositories.
- Sales and document repository reads require an explicit tenant ID.
- Status: Complete.

### Tasks 5–7: Seeds

- Seeded two fixed tenant IDs with deterministic slugs.
- Seeded four demo users, one Admin and one Business User per tenant.
- Seeded 600 sales rows per tenant, totaling 1,200.
- Seeded five categories with two tenant-owned document records per category, totaling 10.
- Seed rerun does not increase sales or document counts.
- Status: Complete.

### Tasks 8–9: Authentication and authorization

- Added HS256 JWT issuance and decoding.
- Added login and `/api/me`.
- Added database revalidation of user, tenant, active state, role, and JWT role.
- Added reusable Admin dependency and tenant-resource policy.
- Added `/api/admin/probe` as a foundation authorization probe.
- Status: Complete.

### Task 10: Docker startup integration

- Pinned PostgreSQL to `pgvector/pgvector:pg16`.
- Added PostgreSQL, migration, seed, and app startup ordering.
- Added PostgreSQL and application health checks.
- The Docker image build is implemented but not fully verified because package downloads repeatedly timed out in the current environment.
- Status: Implemented, image build verification pending network/package-cache availability.

### Task 11: Final integration readiness

- Added unit, integration, auth, and tenant-isolation tests.
- Live PostgreSQL verification: 1,200 sales, 10 documents, 4 users, 2 tenants.
- pgvector extension verified at version `0.8.7`.
- Login, `/api/me`, Admin probe, and Business User 403 behavior verified.
- Status: Ready for separate comprehensive QA and code review.

**Date:** 2026-11-26

**Changelog**

- 2026-11-26: Added backend, frontend, Docker, test, and environment tooling skeleton.
- 2026-11-26: Verified the initial health behavior with a red-to-green TDD cycle.

## Summary

Task 1 created the repository tooling and test layout. The implementation includes a minimal FastAPI entry point, health route, initial typed settings structure, a Vite React shell, Docker/Compose skeleton, environment template, and backend test directories.

No database models, migrations, authentication, JWT, synthetic data, ingestion, RAG, analytics, or routing were implemented.

## Files Created or Modified

- `backend/pyproject.toml`
- `backend/uv.lock`
- `backend/app/__init__.py`
- `backend/app/main.py`
- `backend/app/core/__init__.py`
- `backend/app/core/config.py`
- `backend/app/api/__init__.py`
- `backend/app/api/routes/__init__.py`
- `backend/app/api/routes/health.py`
- `backend/tests/unit/test_app.py`
- `backend/tests/integration/.gitkeep`
- `backend/tests/security/.gitkeep`
- `frontend/package.json`
- `frontend/package-lock.json`
- `frontend/index.html`
- `frontend/vite.config.js`
- `frontend/src/main.jsx`
- `frontend/src/App.jsx`
- `frontend/public/.gitkeep`
- `compose.yaml`
- `Dockerfile`
- `.dockerignore`
- `.env.example`
- `.gitignore`
- `README.md`
- `agent-output/planning/003-milestone-1-foundation.md`

## Dependencies Added

### Python

- FastAPI
- Uvicorn
- Pydantic Settings
- python-dotenv
- pytest
- pytest-cov
- HTTPX
- Ruff

The Python dependency lock is `backend/uv.lock`.

### Frontend

- React
- React DOM
- Vite
- Vite React plugin

The frontend dependency lock is `frontend/package-lock.json`.

## TDD Compliance

| Function/Class | Test File | Test Written First? | Failure Verified? | Failure Reason | Pass After Impl? |
|---|---|---:|---:|---|---:|
| FastAPI health route | `backend/tests/unit/test_app.py` | Yes | Yes | `ModuleNotFoundError: app.main` | Yes |

## Commands Executed

### Setup

- `mkdir -p backend/app/{...} backend/tests/{...} frontend/src frontend/public`
- `cd backend && uv init --package --name pharmsight-backend`
- `cd backend && uv add ...`
- `cd backend && uv add --dev ...`
- `cd frontend && npm install`

### Red verification

- `cd backend && uv run pytest tests/unit/test_app.py`
- Result: failed during collection because `app.main` did not exist. This verified the intended red state.

### Green verification

- `cd frontend && npm install && npm run build`
- Result: Vite production build passed.
- `cd backend && uv run pytest`
- Result: 1 test passed.
- `cd backend && uv run ruff check app tests`
- Result: passed after Ruff import fixes.
- `docker compose config`
- Result: passed.
- `docker build -t pharmsight-task1:test .`
- Result: frontend build passed; backend dependency download failed due a registry/network timeout for Python packages.
- `cd backend && uv run uvicorn app.main:app --host 127.0.0.1 --port 8000`
- Result: local server started.
- `curl -f http://127.0.0.1:8000/api/health`
- Result: `{"status":"ready","service":"pharmsight"}`
- `curl -I http://127.0.0.1:8000/`
- Result: HTTP 200 with static frontend HTML.

## Test Coverage

- Initial unit test verifies the health route response.
- Integration and security directories exist but contain no application behavior tests yet.
- The health route is the only Task 1 behavior under test.

## Code Quality

- Uses one FastAPI application entry point.
- Uses one modular backend package layout.
- Uses one React/Vite static frontend.
- Uses environment configuration through Pydantic Settings.
- No database or provider behavior was added.
- No ChromaDB dependency or package was added.

## Value Statement Validation

The foundation has a runnable backend shell, static frontend shell, test layout, and Docker skeleton. It does not yet provide tenant or synthetic-data value, which is explicitly reserved for later Milestone 1 tasks.

## Outstanding Items

- Docker backend dependency download retry may require a healthier registry/network connection.
- `npm audit` reports development-only findings in Vite/esbuild; production audit reports zero vulnerabilities.
- Task 2 and later Milestone 1 tasks remain unimplemented.
- Docker startup does not yet run migrations or seed data.

## Next Steps

Proceed to QA/code review only for Task 1, then start Task 2 only after explicit instruction.
