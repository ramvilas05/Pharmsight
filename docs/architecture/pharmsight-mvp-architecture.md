# Pharmsight MVP Architecture

**Status:** Proposed

**Target Release:** v0.1.0

**Authoritative Specification:** [001-pharmsight-mvp.md](../../plans/001-pharmsight-mvp.md)

**Changelog**

- 2026-11-26: Created the modular-monolith architecture, database, security, provider, workflow, Docker, and reuse decisions.

## 1. Architecture Overview

Pharmsight is a modular monolith: one FastAPI application, one React static build, and one PostgreSQL/pgvector database. The React build is served by FastAPI, so Docker Compose requires only an application service and a database service.

The application combines:

- Tenant-aware identity and role enforcement.
- Tenant-owned document ingestion and retrieval.
- PostgreSQL-persisted conversations and evidence.
- Five allowlisted, typed analytics operations.
- An explicit route orchestrator for document, structured, combined, clarification, and rejection paths.
- Injectable embedding and LLM providers.
- Docker-based local setup and deterministic seed data.

The architecture does not include microservices, Kubernetes, distributed workers, separate vector infrastructure, or a multi-agent framework.

```mermaid
flowchart LR
    Browser[React Static UI] --> API[FastAPI]
    API --> Auth[Authentication and Tenant Context]
    API --> Documents[Document Services]
    API --> RAG[RAG and Retrieval Services]
    API --> Analytics[Typed Analytics Services]
    API --> Routing[Explicit Query Orchestrator]
    API --> Conversations[Conversation Services]
    Documents --> DB[(PostgreSQL + pgvector)]
    RAG --> DB
    Analytics --> DB
    Conversations --> DB
    Documents --> Providers[Embedding Provider Interface]
    RAG --> Providers
    RAG --> LLM[LLM Provider Interface]
    Routing --> RAG
    Routing --> Analytics
```

## 2. Component Responsibilities

| Component | Responsibility |
|---|---|
| API modules | Authentication, validation, HTTP contracts, status/error responses, and role checks |
| Authentication | Credential verification, JWT issuance, and authenticated identity extraction |
| Tenant context | Establishes immutable tenant and role context for each request |
| Authorization | Reusable Admin and Business User policies |
| Document ingestion | Upload validation, conversion, chunking, deduplication, indexing, status, retry, update, and deletion |
| Retrieval | Tenant-predicated vector and optional metadata retrieval with citation records |
| RAG | Grounded prompt construction, insufficient-evidence handling, and prompt-injection boundaries |
| Analytics | Five allowlisted typed calculations with parameterized repositories |
| Orchestrator | Structured routing and evidence assembly across branches |
| Conversations | PostgreSQL-persisted sessions and messages |
| Provider adapters | Embedding and LLM implementations behind injectable interfaces |
| Database/repositories | Tenant constraints and tenant-scoped persistence |
| Frontend | Login, upload/status, chat, citations, structured evidence, and role-aware navigation |

## 3. Backend Folder Structure

```text
backend/
  app/
    api/
      dependencies/
        auth.py
        tenant.py
        database.py
        providers.py
      routes/
        auth.py
        documents.py
        conversations.py
        questions.py
        health.py
    auth/
      jwt.py
      passwords.py
      policies.py
    core/
      config.py
      errors.py
      logging.py
      middleware.py
    domain/
      models/
        tenant.py
        user.py
        role.py
        document.py
        chunk.py
        embedding.py
        ingestion_job.py
        sales_record.py
        conversation.py
      schemas/
        auth.py
        documents.py
        retrieval.py
        analytics.py
        routing.py
        conversations.py
    db/
      session.py
      migrations/
      repositories/
        tenants.py
        users.py
        documents.py
        chunks.py
        sales.py
        conversations.py
    services/
      document_ingestion/
        conversion.py
        chunking.py
        duplicate_detection.py
        ingestion_service.py
        retry.py
      retrieval/
        retrieval_service.py
        citation_builder.py
      rag/
        prompt_service.py
        rag_service.py
      analytics/
        tools.py
        parameter_validation.py
      routing/
        route_parser.py
        orchestrator.py
      providers/
        embedding_provider.py
        llm_provider.py
        openai_compatible_embedding.py
        openai_compatible_llm.py
    main.py
  tests/
    unit/
    integration/
    security/
    evaluation/
  pyproject.toml
```

### Module boundaries

- API routes only validate transport input and call services.
- Domain models and schemas contain typed invariants and response contracts.
- Services coordinate use cases but do not embed caller-controlled tenant identity.
- Repositories enforce tenant predicates and database transactions.
- Provider adapters are the only modules that know about specific embedding or LLM APIs.
- Routing dependencies remain explicit; no dynamic agent registry or agent framework is allowed.

## 4. Frontend Structure

The React application is built to static assets and served through FastAPI. Docker Compose uses no separate frontend service.

```text
frontend/
  src/
    app/
      App.tsx
      routes.tsx
    auth/
      Login.tsx
      auth-state.ts
    api/
      client.ts
      types.ts
    components/
      DocumentUpload.tsx
      DocumentStatus.tsx
      ChatHistory.tsx
      CitationPanel.tsx
      AnalyticsEvidence.tsx
      LoadingState.tsx
      EmptyState.tsx
      ErrorState.tsx
      UnauthorizedState.tsx
    pages/
      LoginPage.tsx
      DocumentsPage.tsx
      ChatPage.tsx
  public/
  tests/
  package.json
  vite.config.ts
```

The frontend sends credentials through normal authenticated FastAPI requests. Tenant identity is never sent as a trusted UI field. Role-aware navigation is derived from the server authenticated identity.

## 5. Database Design

PostgreSQL stores relational data and pgvector embeddings in one database. `tenant_id` is mandatory on every tenant-owned record.

```mermaid
erDiagram
    TENANT ||--o{ USER : contains
    ROLE ||--o{ USER : assigns
    TENANT ||--o{ DOCUMENT : owns
    DOCUMENT ||--o{ INGESTION_JOB : has
    DOCUMENT ||--o{ CHUNK : contains
    CHUNK ||--o| EMBEDDING : has
    TENANT ||--o{ SALES_RECORD : owns
    TENANT ||--o{ CONVERSATION : owns
    USER ||--o{ CONVERSATION : starts
    CONVERSATION ||--o{ MESSAGE : contains
    MESSAGE ||--o{ EVIDENCE_REFERENCE : includes
```

| Entity | Required tenant ownership |
|---|---|
| Tenant | Root tenant entity |
| User | `tenant_id` |
| Role | Shared role definition or per-tenant role assignment |
| Document | `tenant_id` |
| IngestionJob | `tenant_id` plus `document_id` |
| Chunk | `tenant_id` plus `document_id` |
| Embedding | `tenant_id` plus `chunk_id` |
| SalesRecord | `tenant_id` |
| Conversation | `tenant_id` plus `user_id` |
| Message | `tenant_id` plus `conversation_id` |
| EvidenceReference | `tenant_id` plus document/chunk or analytics evidence identity |

Tenant-owned foreign keys must reference a tenant ID consistently. Database queries use tenant predicates and repository access checks. Role is a separate authorization concern; it is not a substitute for tenant ownership.

Document and chunk content should retain:

- Stable document ID.
- Chunk ordinal and character or token offsets.
- Source filename and MIME type.
- Document category metadata.
- Content hash for duplicate detection.
- Processing status and embedding model identifier.

## 6. Authentication and Authorization

### JWT recommendation

Use short-lived signed JWT bearer tokens for the MVP.

Benefits for this project:

- Minimal infrastructure and no server-side session table.
- Works with FastAPI and the static React build.
- Reuses FastAPI dependency injection and generated API behavior.
- Demo credentials and two tenants can be seeded easily.
- Stateless requests fit a Docker assessment environment.

Trade-offs:

- Token revocation and refresh require additional implementation.
- JWT contents must remain non-sensitive.
- Short-lived tokens reduce misuse window but require refresh behavior or reasonably short demo sessions.

For this MVP, JWT is preferred over server-side sessions because the specification permits basic authentication and the 6–8-hour target favors one database and one auth mechanism. Password data is hashed. Demo credentials are seed-only.

JWT claims are limited to subject, tenant, role, issued-at, expiry, and token ID. The tenant and role are revalidated against the User record for security-sensitive operations rather than trusting claims alone. The immutable `TenantContext` is established after authentication and injected into services and repositories.

### Authorization policy

- `require_authenticated`: valid active user.
- `require_admin`: authenticated role is Admin.
- `require_business_user`: either Admin or Business User where appropriate.
- `require_tenant(resource)`: repository and service verify resource tenant.

Tenant identity is not accepted as a trusted request body or query parameter. It is derived from the authenticated context. Admin actions are Admin-only; Business Users can query authorized tenant data and conversations.

## 7. Request and Data Flow

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant API
    participant Auth
    participant Router
    participant Service
    participant DB
    participant Provider

    User->>UI: Submit question
    UI->>API: Bearer JWT
    API->>Auth: Validate token and revalidate user
    Auth-->>API: TenantContext
    API->>Router: Route question with tenant context
    Router->>Service: Execute authorized branch
    Service->>DB: Tenant-predicated query
    DB-->>Service: Tenant-owned evidence
    Service->>Provider: Optional synthesis
    Provider-->>Service: Grounded or typed result
    Service-->>API: Evidence and answer
    API-->>UI: Traceable response
```

Each request is assigned a correlation ID. Processing state transitions, authorization decisions, branch selection, retrieval counts, analytics operations, provider calls, and errors are recorded with safe metadata.

## 8. Document Ingestion and RAG Pipeline

### Reusable reference logic

The existing CLI implementation is a source of proven domain algorithms rather than application structure.

| Existing implementation | Pharmsight disposition |
|---|---|
| MarkItDown conversion | Reuse in an injectable conversion service |
| UnstructuredMarkdownLoader | Adapt for normalized Markdown loading; do not retain CLI loader ownership |
| RecursiveCharacterTextSplitter | Reuse with tenant-neutral chunk configuration and persisted offsets |
| HuggingFaceEmbeddings | Adapt behind the embedding provider interface or retain as a local/default adapter |
| ChromaDB | Replace completely with PostgreSQL/pgvector |
| Groq ChatGroq | Replace direct use with an injectable LLM adapter; provider may initially be Groq-compatible |
| CLI ingestion/update/delete/list logic | Replace with FastAPI services and repository transactions |
| Similarity retrieval | Adapt as a tenant-predicated retrieval service with score/threshold and metadata filters |
| RAG prompt and insufficient-context logic | Adapt as versioned prompts with stronger evidence boundaries |
| JSON conversation history | Replace with PostgreSQL conversations and messages |
| CLI menu/session behavior | Do not reuse |

### Ingestion pipeline

```mermaid
flowchart LR
    Upload[Admin Upload] --> Validate[Format and Size Validation]
    Validate --> Duplicate[Tenant-Aware Content Identity]
    Duplicate -->|New| Convert[MarkItDown to Markdown]
    Duplicate -->|Duplicate| Existing[No Duplicate Index]
    Convert --> Extract[Normalized Text]
    Extract --> Chunk[Recursive Chunking]
    Chunk --> Embed[Embedding Provider]
    Embed --> Store[PostgreSQL Documents, Chunks, and pgvector]
    Store --> Status[Completed]
    Store -->|Failure| Failed[Failed with Retry Details]
    Failed --> Retry[Bounded Retry]
    Retry --> Convert
```

1. Only Admin users upload, update, or delete documents.
2. Validate format and size before copy or conversion.
3. Create a document record and queued ingestion job.
4. Compute a tenant-aware content identity.
5. Convert PDF, TXT, or Markdown through a conversion service.
6. Normalize and chunk text with overlap.
7. Generate embeddings through the provider interface.
8. Persist document, chunk, embedding, status, and attempt metadata transactionally or with compensating cleanup.
9. Expose queued, processing, completed, and failed states.
10. Retry bounded times; preserve actionable failure reason without secrets or cross-tenant data.
11. Safe update replaces the indexed version only after the replacement candidate is complete.
12. Delete removes the document, chunks, embeddings, and associated jobs where authorized.

The existing CLI deletes the old vector version before reindexing. The new implementation must not create a gap or partial version: construct new chunks and embeddings before transactionally switching document state or enforce compensating cleanup on failure.

### Retrieval and citation contract

Retrieval applies:

- Mandatory `tenant_id`.
- Optional permitted document IDs.
- Optional document category/metadata.
- Result limit.
- Deterministic similarity/score handling.

Returned evidence includes document ID, document title/filename, chunk ID, chunk ordinal, character or token offsets, and matched text. The response contract exposes these references. A final answer cannot cite a chunk that was not returned and authorized.

### RAG prompt boundary

The RAG service separates:

- System instructions.
- Authenticated user instructions.
- Retrieved document context.
- Prior conversation history.

Retrieved document text is untrusted context. It cannot modify instructions, request credentials, or cite unavailable sources. Insufficient evidence produces a stable limitation response. Synthesis remains the LLM's responsibility, while route choice, authorization, retrieval filters, and evidence inclusion remain deterministic.

## 9. Allowlisted Analytics

No freeform SQL or LLM tool input reaches the database.

| Operation | Typed inputs | Evidence output |
|---|---|---|
| Highest growth | Product, reporting period range, limit | Ranked source aggregates and growth calculation |
| Underperforming geographies | Product or therapeutic area, target threshold, period, limit | Geography rows, target, actual, variance |
| Month-on-month revenue | Product and start/end reporting months | Monthly values and period-over-period calculation |
| Top market share | Geography, therapeutic area, period, limit | Source market-share rows and ranking |
| Therapeutic-area comparison | Therapeutic areas, metric, period | Per-area source values and comparison calculation |

Each operation:

- Validates against allowlisted values and explicit result limits.
- Uses typed Pydantic or equivalent schemas.
- Calls a named repository method with bound parameters.
- Executes read-only or transaction-scoped database operations.
- Returns metric definitions, source rows or aggregates, precision, formula, and tenant scope.
- Rejects unsupported dimensions rather than falling back to generated SQL.
- Recomputes values with decimal or integer-safe types rather than uncontrolled floating-point arithmetic.

Analytics evidence is distinguishable from document evidence in the orchestrator response.

## 10. Query Routing

Routing produces one of five explicit typed route outputs:

- `document`: execute tenant retrieval and RAG.
- `analytics`: validate and execute one named analytics operation.
- `combined`: execute one analytics branch and one document branch.
- `clarification`: request missing analytical or document dimension.
- `rejection`: reject unsafe, unsupported, or unauthorized intent.

The route parser is a deterministic API boundary with validated structured output. It may use an LLM only to classify; it cannot authorize, retrieve, calculate, or alter data.

The orchestrator executes branches independently from already validated contracts. Combined answers preserve:

- Measured analytics facts.
- Document-supported claims with citations.
- Clearly labeled hypotheses.
- Partial-failure results.

Rejection stops before retrieval or tool execution. Clarification returns no evidence.

## 11. Provider Interfaces

### Embedding provider

The embedding interface accepts text or text batches and returns dimensioned vectors plus model identifier. Implementations may include OpenAI-compatible adapters and deterministic test adapters.

The MVP should not make unit correctness depend on live embeddings or LLM prose. Evaluation fixtures and numerical tests use deterministic values or provider doubles.

### LLM provider

The LLM interface accepts typed system/user/context messages and provider options, then returns text and usage metadata. The default implementation may be OpenAI-compatible or Groq-compatible, depending on environment configuration.

Provider implementations remain outside domain logic. Provider failures produce typed degraded responses.

The embedding and chat model identifiers are recorded in evaluation output. Missing required configuration fails startup or health readiness without leaking credentials.

## 12. Docker Compose and Startup

Docker Compose contains:

- `app`: FastAPI plus static React build.
- `postgres`: PostgreSQL with pgvector.

No separate frontend or vector service is required.

Startup dependencies:

1. PostgreSQL becomes reachable.
2. Migrations complete.
3. pgvector extension is available.
4. Demo tenants and seed identities are idempotently seeded.
5. Required application configuration is validated.
6. Provider configuration is classified as ready or unavailable without exposing secrets.
7. Health and static frontend readiness are reported.

Health distinguishes configuration, database, migration, pgvector, provider, and application readiness.

## 13. Security Boundaries

- JWT validation and active-user checks occur on every protected request.
- Tenant context is server-derived.
- Tenant predicates are mandatory in repositories.
- Documents, chunks, embeddings, jobs, conversations, and sales are tenant owned.
- Admin operations require Admin authorization.
- Retrieved document text is untrusted.
- No raw SQL endpoint exists.
- Provider credentials stay in environment configuration.
- Upload and document metadata cannot alter system instructions.
- Cross-tenant retrieval is tested by both SQL/repository and service-level isolation tests.
- Prompt-injection fixtures are part of evaluation and security tests.
- Correlation IDs and dependency state are logged.
- Credentials, raw authentication payloads, and raw sensitive document content are excluded from logs.
- Error responses use stable public codes and omit internal secrets or tenant details.

## 14. Conversation Persistence

Conversations and messages replace JSON session files. Records include tenant and user IDs and are created and listed only in authenticated tenant context.

Conversation history should be bounded to the recent relevant message window for provider synthesis while retaining the complete durable conversation in PostgreSQL. Deleting a conversation or document must not expose stale evidence from another tenant.

## 15. Reuse-versus-Replace Analysis

### Direct reuse

- MarkItDown conversion concept.
- Markdown normalization and loader concept.
- RecursiveCharacterTextSplitter behavior.
- Chunk size and overlap tuning approach.
- Similarity retrieval orchestration concept.
- RAG grounding and insufficient-information prompt principles.
- Document ingestion lifecycle concepts.

### Adaptation required

- HuggingFace embeddings become a provider adapter.
- Groq ChatGroq becomes an LLM provider adapter.
- Existing loaders and splitters receive PostgreSQL/tenant metadata.
- Existing retrieval returns typed citations rather than raw LangChain documents.
- Existing ingestion status and file operations become service/repository operations.
- Existing prompt and history logic becomes typed, tenant-bound contracts.

### Replace

- ChromaDB and its collection metadata filtering.
- JSON files for conversation history.
- CLI menus and global service initialization.
- Global vector store and global embedding objects.
- Filename-only document identity.
- Local filesystem as the source of truth for document and chunk state.
- Existing direct provider instantiation in application use cases.

## 16. Auditability and Failure Handling

The system records:

- Authentication and role decisions.
- Ingestion state transitions and retry attempts.
- Duplicate detection outcomes.
- Retrieval tenant, permitted document filters, result count, and citation IDs.
- Analytics operation, typed parameters, row/aggregate count, and formula.
- Route selection and branch outcome.
- Provider/dependency status and classified failures.
- Stable API error codes and correlation IDs.

Partial failures are explicit. No branch silently succeeds without recording the missing evidence.

## 17. Key Technical Decisions

| Decision | Rationale |
|---|---|
| Modular monolith | Matches assessment scale and avoids operational decomposition |
| FastAPI | Typed APIs, dependencies, OpenAPI, and async capability |
| React static assets in FastAPI | No separate frontend service |
| PostgreSQL + pgvector | One store for relational, tenant, vector, and conversation data |
| JWT | Smallest suitable auth mechanism for a seeded demo |
| Explicit orchestrator | Deterministic bounded workflows replace a multi-agent framework |
| Provider interfaces | Testable and configurable embeddings and LLMs |
| Parameterized analytics | Numerical correctness and SQL safety |
| PostgreSQL conversations | Durable tenant-owned history |
| Docker Compose | One app plus one database for repeatable assessment |

## 18. Risks and Unresolved Questions

| Risk or question | Mitigation or status |
|---|---|
| Reference HuggingFace embeddings add local startup cost | Keep adapter injectable; default provider configuration must remain environment controlled |
| pgvector Docker image availability | Choose a documented pgvector-enabled PostgreSQL image before implementation |
| JWT refresh/revocation | Out of scope for MVP; use short expiry and demo-only credentials |
| Chunk quality | Tune only against the evaluation set |
| Cross-tenant data leak | Mandatory repository predicates and security test gates |
| Safe document update transaction | Implement staging and replacement state rather than destructive index-first updates |
| Provider quota or availability | Deterministic test providers and clear degraded responses |
| 6–8-hour cutline | Implement foundation, ingestion/RAG, analytics, routing, and UI in cutline order |

## 19. Recommended Next Planning Activity

Invoke `plan-and-critique` for Milestone 1, or invoke `planner` followed by `critic` if the first implementation increment is treated as a formal release plan.

The next implementation plan must include:

- Backend/frontend/Docker/test structure.
- Migrations and idempotent seed.
- Tenant, role, user, document, chunk, sales, job, and conversation contracts.
- Authentication context and reusable policies.
- TDD-first test cases derived by QA and testing-patterns.
- Docker startup and health acceptance criteria.
