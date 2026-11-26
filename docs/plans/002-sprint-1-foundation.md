# Sprint 1 Plan: Foundation and Synthetic Data

**Status:** Proposed for review

**Source:** [001-pharmsight-mvp.md](./001-pharmsight-mvp.md)

**Milestone:** 1 - Foundation and Synthetic Data

**Target Release:** v0.1.0

## Value Statement

As a pharmaceutical business user or administrator, I want a secure, repeatable MVP foundation with isolated demo tenants and realistic commercial data, so that later document, analytics, and conversational features can be built and verified without redesigning identity or data boundaries.

## Sprint Objective

Establish a runnable modular-monolith foundation before any Milestone 2–8 feature implementation. The sprint must deliver the repository structure, database schema and migrations, synthetic tenants and data, environment configuration, authentication context, role checks, Docker startup, and a focused test baseline.

Sprint 1 does not implement uploads, RAG, analytics tools, routing, or the chat interface.

## Scope

### In Scope

- Backend, frontend, database, Docker, environment, and test directory structure.
- Tenant, user, role, document, chunk, embedding, sales, ingestion job, and conversation data contracts.
- Tenant ownership on every tenant-scoped record.
- At least 1,000 valid synthetic sales records.
- At least five synthetic documents in the required source categories.
- Repeatable database migrations and seed tooling.
- Two isolated demo tenants with Admin and Business User identities.
- Basic JWT or session authentication and reusable role/tenant authorization boundaries.
- Docker Compose startup and environment-variable documentation.
- Unit, integration, security, and Docker-smoke test foundations.

### Out of Scope

- Document upload or extraction.
- Embeddings or vector retrieval.
- LLM orchestration or RAG answers.
- Sales analytics endpoints or generated SQL.
- Conversational UI features beyond a runnable static frontend shell.
- Kubernetes, separate frontend containers, separate vector infrastructure, enterprise SSO, and multi-agent frameworks.

## Preserved Architecture Decisions

- Keep a modular monolith with FastAPI and React.
- Keep PostgreSQL, pgvector, migrations, seed data, tenant metadata, and vector data in the local application stack.
- Serve the React build as static assets from FastAPI; use one application container plus PostgreSQL in Docker Compose.
- Keep provider calls behind injectable boundaries even where Sprint 1 only verifies configuration.
- Keep tenant identity in authenticated request context, never in caller-controlled query parameters.
- Use allowlisted, typed operations and parameterized repositories in later milestones; Sprint 1 adds no unrestricted SQL surface.
- Use deterministic seed and test data; live model prose is not required for Sprint 1 verification.

## Architecture and Technical Constraints

```mermaid
flowchart LR
    Browser[Browser / React static app] --> API[FastAPI API]
    API --> Auth[Auth and tenant context]
    API --> Repositories[Repositories and services]
    Repositories --> DB[(PostgreSQL + pgvector)]
    API --> Provider[OpenAI-compatible provider boundary]
    Compose[Docker Compose] --> API
    Compose --> DB
```

### Recommended Initial Structure

The repository should use a small number of explicit modules rather than framework over-design:

```text
backend/
  app/
    api/
      dependencies/
      routes/
    auth/
    core/
    db/
      migrations/
      repositories/
    domain/
      models/
      schemas/
    services/
      providers/
    main.py
  tests/
    unit/
    integration/
    security/
    fixtures/
  pyproject.toml
frontend/
  src/
  public/
  tests/
  package.json
docker/
compose.yaml
.env.example
README.md
```

The exact module names may be adjusted by the implementation, but responsibilities must remain separated: API handling, authentication/context, domain contracts, database access, provider boundaries, and application startup.

### Backend

- FastAPI for typed HTTP APIs and generated API documentation.
- Pydantic request and response schemas.
- SQLAlchemy or another repository-compatible PostgreSQL adapter may be used if it does not add a second persistence pattern.
- Alembic or an equivalent migration mechanism is used for repeatable schema changes.
- pytest is the test runner; httpx or FastAPI's test client is used for API integration tests.
- Dependency injection is used for database sessions and provider interfaces.

### Frontend

- Small React application with static build output.
- Use a minimal build tool already appropriate to React; no separate frontend service.
- Sprint 1 only needs a runnable shell and build pipeline, unless authentication UI is required to test the foundation.

### Database

- PostgreSQL 15+ with pgvector enabled.
- UUID or integer primary keys may be selected consistently; tenant foreign keys must be explicit.
- Tenant-owned tables contain a required `tenant_id`.
- Shared application concepts remain separate from tenant-owned concepts.
- Migrations seed no production credentials.

### Docker

- Docker Compose provides PostgreSQL/pgvector and the FastAPI application.
- Startup runs migrations and repeatable demo seeding.
- The frontend build is packaged as static assets in the application image.
- The application exposes a health endpoint and clear startup/readiness behavior.

### Testing

- TDD is mandatory for new Sprint 1 feature code.
- Unit tests cover contracts, validation, auth decisions, seed integrity, and configuration behavior.
- Integration tests cover migrations, seed data, database repositories, and authenticated API context.
- Security tests cover cross-tenant and role boundaries even before later endpoints exist.
- Docker smoke tests cover clean startup, migrations, seed repeatability, health, and static asset serving.

## Entities and Relationships

The Sprint 1 schema must define these data contracts:

| Entity | Purpose | Key Relationships |
|---|---|---|
| Tenant | Demo or deployed customer boundary | Owns users, documents, chunks, embeddings, sales, jobs, and conversations |
| User | Authenticated person | Belongs to exactly one Tenant; has a Role |
| Role | Admin or Business User authorization type | Shared or tenant-associated only by the application's explicit role model |
| Document | Uploaded or seeded source metadata | Belongs to Tenant; has one or many chunks |
| Chunk | Text passage prepared for retrieval | Belongs to Document and Tenant |
| Embedding | Vector representation of a chunk | One-to-one or one-to-many with Chunk, depending on provider records, while retaining tenant ownership |
| SalesRecord | Synthetic commercial fact | Belongs to Tenant; stores product, therapeutic area, geography, month, targets, units, market share, and competitor fields |
| IngestionJob | Processing attempt for a document | Belongs to Document and Tenant |
| Conversation | Chat session | Belongs to Tenant and User |

```mermaid
erDiagram
    TENANT ||--o{ USER : contains
    USER }o--|| ROLE : has
    TENANT ||--o{ DOCUMENT : owns
    DOCUMENT ||--o{ CHUNK : has
    CHUNK ||--o{ EMBEDDING : has
    DOCUMENT ||--o{ INGESTION_JOB : processes
    TENANT ||--o{ SALES_RECORD : owns
    TENANT ||--o{ CONVERSATION : owns
    USER ||--o{ CONVERSATION : starts
```

Every tenant-owned record requires `tenant_id`. Every ingestion, retrieval, analytics, conversation, and data-access boundary must receive tenant context from authentication rather than accepting it as a caller-controlled field.

## Dependencies

### Development Prerequisites

- Git.
- Docker Engine and Docker Compose.
- Python 3.11+ and a virtual-environment/package tool.
- Node.js LTS and an npm-compatible package manager.
- PostgreSQL/pgvector is provided through Docker; no local PostgreSQL installation is required for the baseline.
- OpenAI-compatible credentials are not required to pass Sprint 1 tests because providers must be injectable and deterministic fixtures must be available.

### Sprint Dependencies

- Task 1 establishes the structure used by every later task.
- Task 2 establishes migrations and shared contracts used by data seeding and auth.
- Tasks 3–5 depend on Task 2.
- Task 6 depends on Tasks 2 and 5.
- Task 7 can run after the environment/config module exists.
- Task 8 depends on all previous tasks.

## Sprint 1 Tasks

### S1-01: Create the runnable repository structure

**Objective:** Add the backend, frontend, Docker, test, and environment layouts without implementing later milestone features.

**Dependencies:** None.

**Acceptance Criteria:**

- Backend, frontend, migrations, seed, unit/integration/security test, Docker, and environment locations are present and documented.
- The backend starts through a local command and exposes a health route.
- The frontend builds to static assets.
- FastAPI can serve the generated frontend assets.
- One root command or documented Compose command starts the initial system.
- No Milestone 2–8 feature endpoint or multi-agent framework is introduced.

### S1-02: Define tenant-aware data contracts and migrations

**Objective:** Create the initial schema and typed models for the entities in the Sprint 1 ERD.

**Dependencies:** S1-01.

**Acceptance Criteria:**

- Migrations create Tenant, User, Role, Document, Chunk, Embedding, SalesRecord, IngestionJob, and Conversation structures.
- The schema separates tenant identity from shared role/application concepts.
- Every tenant-owned table has a required tenant foreign key and database constraints for tenant ownership where practical.
- Migration upgrade and downgrade/forward-repeat behavior is deterministic.
- A clean database migration succeeds twice without duplicate migration or seed effects.
- Contract tests verify required fields and tenant ownership on tenant-scoped models.

### S1-03: Implement synthetic sales data generation and validation

**Objective:** Generate at least 1,000 realistic, valid sales records for repeatable seed setup.

**Dependencies:** S1-02.

**Acceptance Criteria:**

- The database contains at least 1,000 sales records after a clean seed.
- Records cover products, therapeutic areas, geographies, reporting months, targets, units, market share, and competitors.
- Seeded values satisfy required-field, referential, date/month, and numerical constraints.
- Seeding twice leaves no duplicate records or sequence of contradictory data.
- Independent validation can recompute record count and aggregate totals from the database or source fixture.

### S1-04: Implement synthetic document metadata fixtures

**Objective:** Provide at least five discoverable seeded documents covering the required source categories.

**Dependencies:** S1-02.

**Acceptance Criteria:**

- The seed contains at least five document records, one or more for each required category: market research, competitor intelligence, product performance, industry updates, and commercial strategy.
- Each document has tenant ownership and metadata sufficient for later retrieval filters.
- Document records are discoverable only within their owning tenant.
- Re-seeding does not create duplicate document identities.
- Document fixture categories and metadata are verifiable by a test or seed report.

### S1-05: Seed two isolated tenants and role-specific identities

**Objective:** Create repeatable demo tenants and Admin/Business User credentials.

**Dependencies:** S1-02.

**Acceptance Criteria:**

- One clean startup seeds exactly two isolated demo tenants with clearly documented demo identities.
- Each tenant has at least one Admin and one Business User identity.
- Demo credentials are documented and marked demo-only.
- Seeding twice is idempotent.
- A Tenant B request cannot read or mutate a Tenant A record in tenant-isolation tests.

### S1-06: Establish authentication and authorization context

**Objective:** Derive user, tenant, and role from authenticated request context and add reusable authorization checks.

**Dependencies:** S1-02, S1-05.

**Acceptance Criteria:**

- Both demo roles can authenticate.
- Invalid or missing authentication is rejected predictably.
- The request context exposes authenticated user, tenant, and role.
- Tenant identity is never accepted from a caller-controlled query or body field.
- A reusable Admin-only dependency rejects Business User requests before protected endpoints exist.
- Unit and integration tests cover authenticated, missing, invalid, and insufficient-role cases.

### S1-07: Add complete environment configuration and secret-safe startup

**Objective:** Make all runtime configuration environment-overridden and fail fast with safe diagnostics.

**Dependencies:** S1-01.

**Acceptance Criteria:**

- Database, application, auth, provider, model, and pgvector settings can be overridden through environment variables.
- Required configuration absence produces a clear startup or health diagnostic.
- `.env.example` contains names and demo-safe defaults only.
- No secret or real credential is committed.
- Startup and logs never print secret values or raw authentication payloads.
- Replacing environment values changes runtime configuration reproducibly.

### S1-08: Deliver Docker startup and smoke verification

**Objective:** Make the Sprint 1 foundation start and verify from a fresh environment.

**Dependencies:** S1-02 through S1-07.

**Acceptance Criteria:**

- Docker Compose starts PostgreSQL/pgvector and the application successfully.
- Startup automatically runs migrations and seed tooling.
- Health output distinguishes application, database, migration, and seed readiness.
- A clean restart preserves one correct copy of seeded identities and data.
- The backend API documentation is reachable, and the React static shell is served.
- A smoke test proves a clean startup, API health, frontend asset response, migration state, and seed state.

## Test and Validation Gates

The sprint is complete only when all of the following are demonstrated:

- Clean Docker startup from the documented `.env.example`.
- Migration and seed repeatability.
- At least 1,000 valid sales records.
- At least five categorized synthetic documents.
- Two isolated tenants and both role types.
- Admin/Business User authentication and tenant context tests.
- Security tests proving cross-tenant records are denied.
- Backend and frontend build/test commands are documented.
- No provider credential or live network call is required for repeatable foundation tests.

## Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Schema over-design slows the sprint | Define only the contract fields needed by Milestone 1 and later milestone boundaries |
| Seed logic becomes non-repeatable | Make migrations and seeds idempotent and test them from a clean database |
| Tenant keys are incomplete | Use required foreign keys and security tests before later repositories are added |
| Provider credentials block local work | Inject provider interfaces and use deterministic fixtures |
| Docker setup becomes too heavy | Use one application container and PostgreSQL/pgvector only |
| Frontend tooling delays backend work | Build the static shell with minimal tooling and defer UI behavior |
| Foundation work expands into later features | Explicitly reject upload, RAG, analytics, chat, and orchestration work in this sprint |

## Remaining Gaps

| # | Unknown | Confidence | Blocker | Required Action |
|---|---|---|---|---|
| 1 | Concrete package versions and exact ORM choice | 3 - Inferred | No | Confirm only at implementation setup; preserve FastAPI/PostgreSQL/pgvector/React decisions |
| 2 | JWT versus session authentication implementation | 2 - Original plan allows both | No | Choose JWT unless session requirements emerge, minimizing frontend integration complexity |
| 3 | Whether seed document files or metadata-only records are sufficient | 2 - Plan requires discoverable categories | No | Sprint 1 may seed metadata and later milestone extraction; document body fixtures can be added with ingestion work |

## Critique

**Plan lens:** Complete for a Milestone 1 implementation increment. Tasks are ordered, independent enough to test, and the acceptance criteria are measurable.

**Critique lens:**

- No multi-agent, Kubernetes, separate vector, or separate frontend service work is introduced.
- TDD is included for implementation, but no implementation code or individual test cases are written here.
- Tenant isolation is placed in Sprint 1 rather than deferred, preserving the original cutline.
- One dependency choice, JWT versus session, remains open but is not a blocker because the original plan permits either.
- Package/version selection remains implementation-scoped and should not become an architectural expansion.

**Verdict:** APPROVED WITH REVIEW - proceed to implementation only after the user accepts this Sprint 1 scope and task breakdown.
