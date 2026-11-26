---
ID: 003
Origin: 003
UUID: 7a0d9e6b
Status: Draft
Target Release: v0.1.0
Epic Alignment: Milestone 1 - Foundation and Synthetic Data
---

# Plan 003: Milestone 1 - Foundation and Synthetic Data

**Status:** Ready for QA

**Changelog**

- 2026-11-26: Created executable Milestone 1 implementation plan.
- 2026-11-26: Revised dependency locking, pgvector startup, JWT revalidation, seed distribution, and conversation scope.
- 2026-11-26: Started Task 1 implementation.

## Value Statement

As a pharmaceutical business user or administrator, I want a runnable, tenant-isolated MVP foundation with repeatable demo data and authenticated roles, so that later document, RAG, analytics, and UI work can be implemented without weakening security or traceability.

## Objective

Implement only the secure foundation in Milestone 1. The result must start through Docker Compose, migrate and seed a PostgreSQL/pgvector database, authenticate two demo tenants, enforce Admin and Business User roles, and provide valid synthetic sales and document metadata for later milestones.

## Authority and Constraints

- Authoritative specification: [001-pharmsight-mvp.md](../../../../docs/plans/001-pharmsight-mvp.md)
- Architecture: [pharmsight-mvp-architecture.md](../../../../docs/architecture/pharmsight-mvp-architecture.md)
- ADRs: [001 modular monolith](../../../../docs/architecture/adr/001-modular-monolith.md), [002 PostgreSQL/pgvector](../../../../docs/architecture/adr/002-postgresql-pgvector.md), [003 JWT](../../../../docs/architecture/adr/003-jwt-authentication.md), [004 explicit routing](../../../../docs/architecture/adr/004-explicit-routing-and-allowlisted-analytics.md)
- Python dependencies are managed with `uv`.
- JWT is the approved authentication mechanism.
- PostgreSQL/pgvector is the only database and vector store.
- React static assets are served from FastAPI.
- No document upload/extraction/RAG/LLM, analytics, routing, or conversation API is implemented in this milestone.

## Requested Reference

The requested reference path `docs/reference/01.py` does not exist. The implementation is available at [01.py](../../../../01.py). It is reference-only:

- Extraction, chunking, and grounding concepts may inform later milestones.
- ChromaDB, CLI menus, filename-only identity, direct provider initialization, and JSON history are not copied into Milestone 1.

## Dependencies

```mermaid
flowchart LR
    T1[Repository and Tooling] --> T2[Configuration and Database]
    T2 --> T3[Domain Contracts and Migrations]
    T3 --> T4[Synthetic Sales Seed]
    T3 --> T5[Document Metadata Seed]
    T3 --> T6[Tenants and Users Seed]
    T6 --> T7[JWT and Tenant Context]
    T7 --> T8[Authorization Dependencies]
    T2 --> T9[Health and Docker Startup]
    T4 --> T9
    T5 --> T9
    T8 --> T9
    T9 --> T10[Milestone Verification]
```

## Repository Layout

Create or modify these locations:

```text
backend/
  app/
    api/dependencies/
      auth.py
      database.py
      tenant.py
    api/routes/
      auth.py
      health.py
    auth/
      jwt.py
      passwords.py
      policies.py
    core/
      config.py
      errors.py
      logging.py
    db/
      session.py
      migrations/
      repositories/
        tenants.py
        users.py
        sales.py
    domain/models/
      tenant.py
      user.py
      role.py
      document.py
      chunk.py
      embedding.py
      sales_record.py
      ingestion_job.py
      conversation.py
    domain/schemas/
      auth.py
      health.py
    main.py
  tests/
    unit/
    integration/
    security/
  pyproject.toml
frontend/
  src/
  public/
  package.json
compose.yaml
.env.example
Dockerfile
README.md
```

Milestone 1 may define all contracts, but it must not expose document upload, chunk retrieval, RAG, analytics, routing, or conversation operations.

## Implementation Tasks

### Task 1: Create repository tooling and test layout

**Depends on:** None

**Create or modify:**

- `backend/pyproject.toml`
- `backend/app/main.py`
- `backend/app/core/config.py`
- `backend/tests/unit/`
- `backend/tests/integration/`
- `backend/tests/security/`
- `frontend/package.json`
- `frontend/src/`
- `frontend/public/`
- `compose.yaml`
- `.env.example`
- `Dockerfile`

**Commands:**

```bash
cd backend
uv init --package
uv add fastapi uvicorn[standard] sqlalchemy alembic pydantic-settings psycopg[binary] python-jose[cryptography] passlib[bcrypt] python-multipart pgvector
uv add --dev pytest pytest-cov httpx ruff
cd ../frontend
npm install
npm run build
```

Use fixed dependency versions for the implementation work. Do not add a second database adapter, ORM, or frontend framework.
Require `uv.lock` plus a committed frontend lockfile before the milestone is accepted.

**Expected output:**

- Backend can start in a local process or container.
- React build output is generated.
- Test directories exist and pytest/ruff commands are documented.
- FastAPI exposes only foundational configuration and health behavior.

**Acceptance criteria:**

- `uv run pytest` discovers the test suite.
- `uv run ruff check app tests` succeeds.
- React build completes.
- No document ingestion or RAG module is exposed.

### Task 2: Add environment configuration and startup validation

**Depends on:** Task 1

**Create or modify:**

- `backend/app/core/config.py`
- `backend/app/main.py`
- `backend/app/api/routes/health.py`
- `backend/app/core/errors.py`
- `.env.example`

**Commands:**

```bash
cd backend
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**Required settings:**

- Database URL
- JWT signing secret and issuer
- JWT expiry
- Demo authentication enablement
- Application environment
- OpenAI-compatible provider variables may be documented only; they are not required for Milestone 1
- Embedding and chat model values may be documented only

**Expected output:**

- Environment values are strongly typed.
- Startup rejects missing required database/auth configuration with a safe startup error.
- `.env.example` contains demo-safe placeholders only.
- Health endpoint distinguishes configuration and database readiness.

**Unit and integration tests:**

- Missing required setting is rejected.
- Environment override changes runtime configuration.
- Secret values never appear in errors or health responses.

**Acceptance criteria:**

- No real credential is committed.
- No secret value appears in logs or API responses.
- Configuration is entirely environment overrideable.

### Task 3: Create domain contracts and database migrations

**Depends on:** Tasks 1 and 2

**Create or modify:**

- `backend/app/domain/models/tenant.py`
- `backend/app/domain/models/user.py`
- `backend/app/domain/models/role.py`
- `backend/app/domain/models/document.py`
- `backend/app/domain/models/chunk.py`
- `backend/app/domain/models/embedding.py`
- `backend/app/domain/models/sales_record.py`
- `backend/app/domain/models/ingestion_job.py`
- `backend/app/domain/models/conversation.py`
- `backend/app/db/session.py`
- `backend/app/db/migrations/versions/001_foundation.py`

Before migration implementation, select and document a stable PostgreSQL image that includes pgvector. Health startup must verify the extension before seed execution.

**Commands:**

```bash
cd backend
uv run alembic init app/db/migrations
uv run alembic revision -m "foundation tenant data contracts"
uv run alembic upgrade head
```

**Schema requirements:**

- Tenant root entity.
- User belongs to exactly one tenant.
- Shared role model with `Admin` and `Business User` values.
- Document and chunk belong to tenant and document.
- Embedding belongs to tenant and chunk.
- Sales record belongs to tenant and stores product, therapeutic area, geography, reporting month, target, units, market share, and competitor fields.
- Ingestion job belongs to tenant and document.
- Conversation belongs to tenant and user.
- Conversation is a foundation contract only; no message or evidence-reference table or API is required in Milestone 1.

**Expected output:**

- A forward migration creates pgvector, tenants, roles, users, documents, chunks, embeddings, sales, jobs, and conversations.
- All tenant-owned tables have non-null `tenant_id`.
- Foreign keys ensure tenant consistency where practical.
- Upgrade and downgrade are deterministic.

**Contract and migration tests:**

- Required fields are enforced.
- Tenant-owned models reject missing tenant ownership.
- Migration succeeds from a fresh database.
- Migration remains successful on a second clean setup.

**Acceptance criteria:**

- A clean migration creates all required tables.
- Tenant-owned records cannot be created without tenant identity.
- Shared role values exist before seeded users.

### Task 4: Add database dependencies and tenant repositories

**Depends on:** Task 3

**Create or modify:**

- `backend/app/api/dependencies/database.py`
- `backend/app/db/repositories/tenants.py`
- `backend/app/db/repositories/users.py`
- `backend/app/db/repositories/sales.py`
- `backend/app/domain/schemas/auth.py`

**Expected output:**

- FastAPI database-session dependency.
- Tenant and user repository methods require explicit tenant context.
- Sales repository methods require tenant context even in foundation tests.
- Repository interfaces do not accept tenant identity as caller-controlled request data.

**Unit and integration tests:**

- Repository call without tenant context is rejected.
- Tenant A query cannot return Tenant B rows.
- Database transaction failure rolls back seed or repository changes.

**Acceptance criteria:**

- No foundation repository performs an unscoped tenant query.
- Tenant boundaries are tested at repository level.

### Task 5: Generate and validate at least 1,000 synthetic sales records

**Depends on:** Tasks 3 and 4

**Create or modify:**

- `backend/app/db/seeds/sales_seed.py`
- `backend/app/db/seeds/fixtures/sales.csv` or deterministic generated fixture
- `backend/tests/unit/test_sales_seed.py`
- `backend/tests/integration/test_sales_seed.py`

**Commands:**

```bash
cd backend
uv run python -m app.db.seeds
uv run python -m app.db.seeds.validate
```

**Expected output:**

- At least 1,000 records split consistently across both tenants or seeded in the two required tenant fixtures.
- Required dimensions include product, therapeutic area, geography, reporting month, target, units, market share, and competitor.
- Values satisfy required-field and numerical constraints.
- Seed documented fixture distributions for Tenant A and Tenant B, totaling at least 1,000 valid records.

**Validation:**

- Independent record count and tenant distribution.
- No negative units or invalid percentage ranges.
- Reporting month is valid.
- Foreign keys resolve to seeded tenants/products or seeded fixture values.

**Acceptance criteria:**

- Database and source fixture contain at least 1,000 valid records.
- Re-seeding is idempotent.
- Independent recomputation can verify seed totals.

### Task 6: Seed at least five categorized synthetic documents

**Depends on:** Task 3

**Create or modify:**

- `backend/app/db/seeds/document_seed.py`
- `backend/app/db/seeds/fixtures/documents.json`
- `backend/tests/unit/test_document_seed.py`
- `backend/tests/integration/test_document_seed.py`

**Document categories:**

- Market research
- Competitor intelligence
- Product performance
- Industry updates
- Commercial strategy

**Expected output:**

- One or more tenant-owned document metadata records for every required category.
- Document title, type, category, tenant, stable source filename/type, content hash, and status metadata.
- No document file extraction or vector embedding in this milestone.

**Acceptance criteria:**

- Five categories are discoverable by metadata.
- Every document is tenant-owned.
- Re-seeding creates no duplicate document identities.
- Tenant A cannot list Tenant B documents.

### Task 7: Seed two tenants and four demo identities

**Depends on:** Tasks 3, 5, and 6

**Create or modify:**

- `backend/app/db/seeds/tenant_seed.py`
- `backend/app/db/seeds/user_seed.py`
- `backend/app/db/seeds/__init__.py`
- `backend/app/db/seeds/__main__.py`
- `backend/app/db/repositories/users.py`
- `backend/tests/integration/test_seed_isolation.py`

**Demo identities:**

- Tenant A: Admin and Business User.
- Tenant B: Admin and Business User.

**Expected output:**

- Idempotent seed creates two tenants and four demo users.
- Password hashes are stored, never plaintext.
- Demo credentials are documented in README with demo-only labels.

**Acceptance criteria:**

- Re-seeding creates no duplicate tenant or user records.
- All four identities authenticate.
- Cross-tenant user and data lookups are denied or return no other-tenant data.

### Task 8: Implement JWT authentication and request tenant context

**Depends on:** Tasks 3, 4, and 7

**Create or modify:**

- `backend/app/auth/jwt.py`
- `backend/app/auth/passwords.py`
- `backend/app/api/dependencies/auth.py`
- `backend/app/api/dependencies/tenant.py`
- `backend/app/api/routes/auth.py`
- `backend/app/domain/schemas/auth.py`
- `backend/tests/unit/test_jwt.py`
- `backend/tests/integration/test_auth.py`
- `backend/tests/security/test_tenant_context.py`

**Commands:**

```bash
cd backend
uv run pytest tests/unit/test_jwt.py tests/integration/test_auth.py
curl -i -X POST http://localhost:8000/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"...","password":"..."}'
curl -i http://localhost:8000/api/me \
  -H 'Authorization: Bearer <token>'
```

**Expected output:**

- Login issues a short-lived JWT.
- Claims contain subject, tenant, role, issued-at, and expiry only.
- Protected dependency revalidates active user and role against PostgreSQL.
- Protected dependencies re-load current user, tenant, and role for every security-sensitive request.
- Request context contains immutable user, tenant, and role values.
- Tenant identity cannot be supplied through body or query parameters.

**Acceptance criteria:**

- Valid demo credentials authenticate.
- Missing, invalid, expired, and forged tokens are rejected.
- JWT claims cannot override a tenant or role stored for the active user.
- `GET /api/me` exposes only the authenticated tenant/user context.

### Task 9: Implement reusable authorization dependencies

**Depends on:** Task 8

**Create or modify:**

- `backend/app/auth/policies.py`
- `backend/app/api/dependencies/auth.py`
- `backend/app/api/dependencies/tenant.py`
- `backend/tests/unit/test_policies.py`
- `backend/tests/security/test_role_enforcement.py`

**Expected output:**

- Reusable `require_authenticated`, `require_admin`, and `require_business_user` dependencies.
- Reusable tenant-resource policy.
- Stable insufficient-authentication and insufficient-role error responses.

**Unit and security tests:**

- Admin allows Admin.
- Admin may satisfy explicitly allowed business-user operations if policy chooses it.
- Business User is rejected for Admin-only operations.
- Tenant mismatch is rejected.
- Tenant context is derived from authenticated request state.

**Acceptance criteria:**

- A foundation protected route rejects missing, wrong-role, and wrong-tenant requests predictably.
- Authorization logic is reused rather than duplicated in routes.

### Task 10: Add Docker startup and health verification

**Depends on:** Tasks 2–9

**Create or modify:**

- `compose.yaml`
- `Dockerfile`
- `backend/app/api/routes/health.py`
- `backend/app/db/seeds/__main__.py`
- `backend/app/main.py`
- `backend/tests/integration/test_docker_startup.py`
- `README.md`

**Commands:**

```bash
docker compose up --build
docker compose ps
curl -i http://localhost:8000/api/health
docker compose down -v
docker compose up --build
docker compose down
```

**Startup behavior:**

1. PostgreSQL starts and accepts connections.
2. pgvector extension is enabled.
3. Alembic migrations run.
4. Tenant, user, sales, and document seeds run idempotently.
5. FastAPI starts.
6. Static React assets are available.

**Expected output:**

- Clean startup creates data once.
- Restart from an existing database creates no duplicates.
- Health response distinguishes database, migration, seed, and application readiness.
- API documentation is reachable.

**Acceptance criteria:**

- Frontend static assets are served by FastAPI.
- The application container does not require a separate frontend container.
- PostgreSQL/pgvector is the only data service.
- Clean startup and existing-volume restart both pass.

### Task 11: Add final integration and security verification

**Depends on:** Tasks 1–10

**Create or modify:**

- `backend/tests/integration/test_foundation.py`
- `backend/tests/security/test_cross_tenant_isolation.py`
- `backend/tests/security/test_role_enforcement.py`
- `README.md`

**Commands:**

```bash
cd backend
uv run pytest
uv run pytest --cov=app --cov-report=term-missing
uv run ruff check app tests
cd ../frontend
npm test
npm run build
cd ..
docker compose up --build -d
curl -i http://localhost:8000/api/health
curl -i http://localhost:8000/docs
docker compose down
```

**Expected output:**

- Unit, integration, security, frontend-build, and Docker smoke verification are reproducible.
- Cross-tenant and role checks are part of a final security gate.
- README documents setup, demo credentials, migrations, seeds, and test commands.

**Acceptance criteria:**

- All test suites pass.
- Docker startup is repeatable.
- Milestone acceptance criteria below are all satisfied.

## TDD Requirement

For every new production function or class:

1. Write the behavioral test first.
2. Run it and capture the failure.
3. Implement the smallest code that passes it.
4. Run focused tests, then full verification.
5. Record test-first evidence in the implementation document.

Mocks may isolate external providers or HTTP infrastructure, but must not replace database integration tests or tenant-isolation checks.

## Milestone Acceptance Criteria

Milestone 1 is complete only when:

- A clean Docker Compose startup succeeds.
- Alembic migrations enable pgvector and create all foundation entities.
- Two demo tenants and four role-specific demo identities exist.
- At least 1,000 valid sales records are seeded.
- At least five synthetic document metadata records cover every required category.
- Both roles authenticate through JWT.
- Tenant identity comes only from authenticated context.
- Every tenant-owned table has tenant ownership and repository enforcement.
- Admin-only behavior rejects Business Users.
- Tenant A cannot read, mutate, or list Tenant B foundation data.
- Seed, migration, and Docker restart behavior is repeatable.
- Environment configuration has safe fail-fast behavior.
- Secrets do not appear in logs or responses.
- API docs, frontend static assets, README setup, unit tests, integration tests, security tests, and Docker smoke tests work.

## Postponed to Later Milestones

- PDF/TXT/Markdown upload and extraction.
- MarkItDown, loader, and recursive text splitter implementation.
- Chunk embedding and pgvector retrieval.
- Document ingestion status APIs and retry UI.
- Document updates/deletes beyond seed metadata.
- RAG prompts, citations, prompt-injection handling, and insufficient-evidence responses.
- Conversation message APIs and PostgreSQL history behavior.
- Structured analytics tools.
- Query routing.
- React chat/upload workflow.
- Evaluation runner and baseline questions.
- Full centralized observability and UI polish.

## Risks

| Risk | Mitigation |
|---|---|
| Docker/pgvector setup consumes the timebox | Use one app and one pgvector PostgreSQL service; verify startup before seed complexity |
| JWT setup hides tenant enforcement gaps | Revalidate database identity and test role/tenant on every foundation dependency |
| Seed generation becomes inconsistent | Use deterministic fixture generation and independent validation |
| SQLAlchemy/Alembic setup is unnecessarily complex | Keep one ORM/migration mechanism and focused models |
| Frontend setup delays foundation | Build only static shell output; do not add UI workflows |
| Provider configuration distracts from Milestone 1 | Document variables only; no provider call or implementation |
| Cross-tenant leak appears later | Add repository and security tests now |

## Open Questions

- Exact package versions remain implementation choices; they must be pinned and reviewed.
- Demo credential values remain implementation choices; they must be demo-only and documented.
- `01.py` is not present under `docs/reference/`; the root `01.py` is the only available reference and will not determine Milestone 1 architecture.
