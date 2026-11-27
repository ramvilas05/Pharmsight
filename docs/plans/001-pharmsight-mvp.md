---
ID: 001
Origin: 001
UUID: 0bf7a9c4
Status: Active
---

# Plan 001: Pharmsight MVP

**Target Release:** v0.1.0

**Epic Alignment:** Technical case study: AI-powered pharma intelligence platform

**Status:** In Progress

**Changelog**

- 2026-11-26: Created initial implementation-ready MVP plan.
- 2026-11-26: Recorded resolved repository, provider, demo setup, UI, and vertical-slice decisions.
- 2026-11-26: Added project overview and assessment cutline; moved tenant/auth foundations ahead of data features.
- 2026-11-27: Added remaining reliability, provider-evaluation, retry-failure coverage, and release-readiness work.

## Value Statement

As a pharmaceutical business user, I want secure, traceable retrieval and analysis across enterprise documents and sales data, so that I can make faster and better-informed commercial decisions.

## Project Overview

Pharmsight is a demonstrable pharma-intelligence application, not a general-purpose chatbot. It combines two authorized evidence sources—commercial sales records and synthetic pharma documents—so users can ask document questions, calculate sales metrics, or ask a question that needs both. Answers should distinguish sourced facts from hypotheses and expose the document references or data evidence behind them.

The planned flow is: authenticate and establish the user's tenant; ingest and index authorized documents; route a question to document retrieval, a fixed analytics operation, both, or clarification/rejection; then return a traceable answer in a small web interface. The application is a separate `pharmsight-mvp` repository; this workspace contains the plan, not the application implementation.

## Objective

Create a working MVP in a separate application repository that demonstrates document ingestion, RAG with source references, controlled structured analytics, workflow orchestration, a lightweight conversational UI, tenant-aware authentication and authorization, Docker-based execution, automated tests, and an evaluation set.

The assessment recommends 6–8 hours of development. The implementation must therefore establish the secure end-to-end demonstration slice first, then use remaining time for completeness and polish. The MVP must not trade away tenant isolation, numerical correctness, or source traceability to meet the timebox.

## Assumptions

- The application is a new greenfield service with no existing deployment or identity provider.
- PostgreSQL is the primary relational store and vector store; pgvector is preferred to minimize operational components.
- FastAPI provides the backend; React provides the web interface.
- OpenAI or a compatible provider supplies embeddings and chat completions.
- The application repository will be named `pharmsight-mvp`.
- Demo authentication will seed two isolated demo tenants and local role-specific credentials automatically.
- The UI will be served by FastAPI rather than as a separate frontend container.
- The frontend will be a small React application built to static assets and served by FastAPI, keeping the local runtime to one application service.
- Synthetic data may contain fictional tenants, products, geographies, and documents.
- One relational database instance may serve all tenants only if every tenant-scoped query enforces tenant identity at the application and data-access boundaries.
- Docker Compose is sufficient for local and assessment demonstration; Kubernetes is out of scope for MVP.
- Basic JWT or session authentication is sufficient for Admin and Business User roles.
- The MVP target is 10–20 representative evaluation questions, with at least 10 explicitly represented.
- The application is a modular monolith: PostgreSQL with pgvector keeps relational, vector, and tenant metadata together; FastAPI provides typed APIs and generated documentation; explicit routing and allowlisted analytics tools are preferred over a multi-agent framework for this bounded workflow.
- LLM calls may classify or synthesize, but authorization, retrieval filters, and numeric calculations remain deterministic application/database operations.

## Scope

The plan covers:

- Synthetic sales dataset with at least 1,000 records.
- At least five synthetic unstructured documents across the required source types.
- Upload, extraction, chunking, embeddings, indexing, status, retries, deduplication, and metadata.
- Tenant-aware RAG retrieval, grounded responses, citations, insufficient-information handling, metadata filters, and prompt-injection resistance.
- Controlled analytics for the documented sales questions without unrestricted LLM-generated SQL.
- Query routing across document, structured, combined, clarification, and rejection paths.
- Responsive conversation interface with upload, status, history, loading, errors, and source/result presentation.
- Admin and Business User roles, tenant isolation, secret handling, and unsafe-tool protection.
- Automated unit, integration, security, and evaluation tests.
- Architecture diagram, database schema, API documentation, README, and Docker execution.

The plan excludes production-scale SLA guarantees, enterprise SSO, real-world medical claims, long-running distributed job infrastructure, fine-grained document attributes beyond tenant/document metadata, and multi-cloud deployment.

## Delivery Priority and MVP Cutline

Deliver in this order; do not start UI polish or optional platform work before the core data and security paths work:

1. **Secure foundation:** Docker Compose, migrations, two synthetic tenants, seeded Admin and Business User identities, tenant-scoped data contracts, and the 1,000+ sales records / five source documents.
2. **Document evidence:** Admin upload, extraction, duplicate handling, visible processing status, bounded retry, tenant-scoped retrieval, cited answers, and explicit insufficient-evidence behavior.
3. **Numerical evidence:** the five documented analytics operations as validated allowlisted functions, with parameterized queries and independently verifiable results.
4. **Combined workflow:** explicit document / analytics / combined / clarification / rejection routes; composite answers separate measured facts, cited document claims, and hypotheses.
5. **Demonstration and proof:** minimal role-aware upload/chat UI, at least 10 evaluation questions, automated cross-tenant document and sales-data denial tests, and working setup/API documentation.

This is the completion gate for the assessment MVP. If time remains, improve retrieval quality, error/retry visibility, conversation history, evaluation reporting, accessibility, and operational observability. Defer multi-agent frameworks, Kubernetes, separate vector infrastructure, enterprise SSO, production-scale workers, and visual polish. All non-deferred functional requirements remain in scope for the complete MVP.

## Resolved Decisions

- Repository: `pharmsight-mvp`.
- Provider: OpenAI-compatible embeddings and chat completions configured through environment credentials.
- Demo setup: Docker/startup tooling seeds two isolated tenants and role-specific demo credentials automatically.
- UI deployment: a small React frontend is built as static assets and served by FastAPI; Docker Compose does not require a separate frontend service.

Provider interfaces remain injectable so tests do not require external credentials. Use `text-embedding-3-small` as the default OpenAI embedding model because the synthetic MVP corpus does not require a larger embedding model; allow provider/model configuration and record the selected identifier with evaluation results. Test correctness must not depend on live model prose. Start with token-based chunks large enough to preserve a coherent passage and modest overlap to retain boundary context; tune only against the evaluation set. pgvector is selected to reduce infrastructure and keep tenant metadata and embeddings in one database; a separate vector service is not required unless measured needs justify it.

## Plan

### Milestone 1: Foundation and Synthetic Data

**Objective:** Establish a runnable application foundation, tenant-aware identity boundary, and realistic local datasets before building any data feature.

**Work:**

1. Create the backend, frontend, Docker, environment, and test directory structure.
2. Define tenant, user, role, document, chunk, embedding, sales, ingestion job, and conversation data contracts, including tenant ownership on every tenant-scoped record.
3. Generate at least 1,000 synthetic sales records covering products, therapeutic areas, geographies, reporting months, targets, units, market share, and competitors.
4. Generate at least five synthetic documents covering market research, competitor intelligence, product performance, industry updates, and commercial strategy.
5. Provide database migrations and seed tooling for repeatable local setup, including two tenants with demo Admin and Business User identities.
6. Implement authentication and role/tenant context establishment for requests; define shared authorization and tenant-scoping boundaries for downstream repositories and services.
7. Document environment variables and fail fast when required credentials or configuration are absent.

**Dependencies:** None.

**Acceptance criteria:**

- A clean Docker Compose startup seeds two isolated demo tenants and sample data.
- The sales dataset contains at least 1,000 valid records.
- All five required document categories exist and are discoverable by metadata.
- The database schema separates tenant identity from shared application concepts, and tenant-owned records have an enforceable tenant key.
- Both demo roles authenticate; Admin-only operations have a reusable authorization check before data endpoints are added.
- Tenant identity comes from the authenticated request context, not a caller-controlled query parameter.
- API configuration can be overridden entirely through environment variables.

### Milestone 2: Document Ingestion and Knowledge Management

**Objective:** Implement reliable document processing with traceable metadata and tenant isolation.

**Work:**

1. Add authenticated upload and document management APIs for Admin users.
2. Extract text from supported PDF/TXT/Markdown inputs with a clear unsupported-format response.
3. Use a small to medium overlap-based chunk strategy to preserve context while limiting retrieval noise.
4. Generate embeddings through an injectable provider and persist vectors in pgvector.
5. Store document, chunk, status, processing attempt, duplicate, and tenant metadata.
6. Detect duplicates using content identity before creating redundant chunks or embeddings.
7. Track queued, processing, completed, and failed states and expose status through APIs.
8. Implement bounded retry behavior and preserve actionable failure information without exposing secrets or tenant data.

**Dependencies:** Milestone 1.

**Acceptance criteria:**

- Upload, processing, completed, failed, and retry states are visible through APIs.
- Text extraction and chunk metadata survive processing and are queryable.
- Duplicate uploads do not create duplicate indexed content.
- A simulated processing failure can be retried successfully.
- Vector retrieval is always constrained by tenant and permitted-document metadata.

### Milestone 3: Retrieval-Augmented Generation

**Objective:** Produce document-grounded answers with citation and insufficient-evidence behavior.

**Work:**

1. Implement tenant-scoped hybrid or vector retrieval with metadata filtering.
2. Return document and chunk references through the internal response contract.
3. Build prompt templates that distinguish retrieved evidence, user instructions, and untrusted document text.
4. Add insufficient-context responses instead of unsupported factual claims.
5. Add prompt-injection handling that ignores instructions embedded in retrieved content or upload metadata.
6. Prevent cross-tenant retrieval by applying tenant predicates before vector similarity and as a second authorization check.

**Dependencies:** Milestone 2.

**Acceptance criteria:**

- Representative document questions use relevant chunks and return verifiable references.
- Insufficient-information questions produce an explicit evidence limitation rather than a fabricated answer.
- Prompt-injection text cannot override system instructions or reveal other tenant context.
- A tenant isolation test proves that Tenant B cannot retrieve Tenant A documents.
- Retrieved context and returned citations remain consistent for the same evaluation input.

### Milestone 4: Controlled Structured Analytics

**Objective:** Provide accurate, traceable answers over the sales dataset without unrestricted SQL.

**Work:**

1. Define a closed set of validated analytics tools: highest growth, underperforming geographies, month-on-month revenue, top market share, and therapeutic-area comparison.
2. Validate parameters against allowlisted products, geographies, periods, therapeutic areas, and result limits.
3. Implement typed tool inputs and outputs with numerical precision and row-level traceability.
4. Restrict database access to parameterized repository queries, read-only transactions, and tenant-scoped data.
5. Produce structured evidence including metric definitions, source rows or aggregates, and calculation details.
6. Enforce output limits and reject ambiguous or unsupported calculations.

**Dependencies:** Milestone 1.

**Acceptance criteria:**

- All representative structured questions execute through declared tools rather than generated SQL.
- Calculated values match independent verification against the source dataset.
- Invalid inputs and unsupported scopes are rejected predictably.
- Analytics responses include enough evidence to reproduce and trace the result.
- Cross-tenant sales queries cannot access another tenant’s records.

### Milestone 5: Workflow Orchestration

**Objective:** Route one user query through document, structured, combined, clarification, or rejection workflows.

**Work:**

1. Use a lightweight orchestrator with explicit route types instead of introducing agents unless boundaries require independent state or tools.
2. Select retrieval, analytics, combined, clarification, or rejection steps from validated structured routing output.
3. Execute composite workflows by collecting sales evidence and supporting document evidence.
4. Consolidate findings into evidence-backed statements and clearly labeled hypotheses.
5. Include references for both source types and preserve intermediate evidence for traceability.
6. Return predictable degraded behavior if one branch fails while the other remains usable.

**Dependencies:** Milestones 2, 3, and 4.

**Acceptance criteria:**

- The documented routing classes are exercised by representative queries.
- Composite answers separate measured performance from document-supported rationale and hypotheses.
- Clarification requests occur for underspecified analytical dimensions.
- Rejected queries do not trigger retrieval or unsafe tool execution.
- Partial document or analytics failure produces an explicit result rather than silent omission.

### Milestone 6: Conversational Web Interface

**Objective:** Deliver the essential demonstration experience for upload and conversation workflows.

**Work:**

1. Implement Admin upload/document status and data management screens.
2. Implement chat history, loading, error, and retry states.
3. Render source references and structured analytical results distinctly.
4. Add role-aware navigation and no-success UI states for unauthorized actions.
5. Keep the frontend responsive and accessible at basic keyboard and layout levels.

**Dependencies:** Milestones 2, 3, 4, and 5.

**Acceptance criteria:**

- A user can upload, observe processing status, and query a completed document.
- A user can submit document, structured, and composite questions.
- Citations and analytical evidence are visible in the interface.
- Login, role, loading, empty, error, and unauthorized states are represented.
- The interface is usable at desktop and narrow viewport widths.

### Milestone 7: Security, Reliability, and Operations

**Objective:** Harden cross-cutting request handling and operations after the tenant/auth foundation and core flows are in place.

**Work:**

1. Audit role enforcement and tenant scoping across ingestion, retrieval, analytics, jobs, and conversations; close any missing boundary before release.
2. Centralize request validation and error responses.
3. Treat credentials as environment/secret inputs and prevent them from reaching logs or responses.
4. Add structured application logs with correlation IDs and dependency boundary events.
5. Classify errors and record document processing, retrieval, analytics, orchestration, and authentication outcomes.
6. Add Docker health and repeatable startup behavior.

**Dependencies:** Milestones 1–6.

**Acceptance criteria:**

- Admin-only actions reject Business User requests, and tenant-isolation tests pass for document and sales-data paths.
- Logs contain correlation and status information but exclude credentials and raw sensitive payloads.
- Health checks and startup logs clearly distinguish configuration, database, vector, and provider readiness.
- Centralized error handling produces stable API response shapes.

### Milestone 8: Evaluation, Documentation, and Release

**Objective:** Make the MVP demonstrable, verifiable, and ready for assessment.

**Work:**

1. Prepare at least 10 representative questions across document, structured, combined, insufficient, unauthorized, and prompt-injection categories.
2. Add an evaluation runner that records expected behavior, actual response, references, route, and pass/fail.
3. Generate baseline evaluation results and document known limitations.
4. Create an architecture diagram and database schema artifact.
5. Document setup, credentials, seed data, API access, Docker execution, design rationale, and remaining implementation work.
6. Verify API documentation, README instructions, and clean startup from a fresh environment.
7. Perform the release milestone for v0.1.0: version references, changelog, tests, and user approval before commit/tag.

**Dependencies:** Milestones 1–7.

**Acceptance criteria:**

- The evaluation set contains at least 10 questions in the required categories.
- Baseline results and limitations are reproducible from repository instructions.
- The architecture and database artifacts reflect implemented components.
- README setup works from a clean environment.
- The app, tests, seed data, API docs, and design rationale are available in the separate repository.
- v0.1.0 release metadata is consistent only after manual review and approval.

## Testing Strategy

- Unit tests for extraction, chunking, duplicate detection, analytics calculations, input validation, role checks, and routing parsers.
- Integration tests for upload-to-indexing, retrieval, database transactions, provider boundaries, and API authentication.
- Contract tests for analytics tool inputs/outputs and retrieval result shapes.
- Security tests for tenant isolation, role enforcement, prompt-injection handling, credential exposure, and unsafe tool attempts.
- End-to-end tests for upload, status, document query, structured query, composite query, and conversation history.
- Evaluation testing for grounding quality, citation coverage, refusal behavior, route correctness, and representative answer accuracy.
- Docker smoke tests for clean startup, migrations/seeding, health, and frontend/backend connectivity.

No test case count or individual prompt fixture is defined here; implementer and QA will derive executable cases from this strategy.

## Validation

- Independent validation of the sales dataset: record count, required fields, referential consistency, and numeric constraints.
- Independent recomputation of all example analytics questions from the CSV or database.
- RAG grounding review: every cited claim should trace to an available chunk or explicitly be classified as a hypothesis.
- Tenant isolation probe with two seeded tenants and deliberately disallowed document/data requests.
- Clean-machine Docker startup and API smoke tests.
- Evaluation report generated after a repeatable seed and with provider/model identifiers recorded.
- Logs and error responses reviewed for secret and sensitive payload leakage.
- API and UI functional walkthrough using the documented demo credentials.

## Risks

| Risk                                                    | Mitigation                                                                                                                           |
| ------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Provider availability or quota limits block AI features | Inject provider boundaries; provide deterministic fixtures or a compatible local fallback for local verification.                    |
| pgvector setup complexity exceeds assessment time       | Prefer managed local pgvector in Docker and keep repository abstractions simple.                                                     |
| Unrestricted SQL or tool abuse                          | Expose only allowlisted typed analytics tools and parameterized repositories; no raw SQL endpoint or LLM SQL generation.             |
| Cross-tenant leakage                                    | Require tenant predicates at ingestion, retrieval, analytics, job, and conversation boundaries; add an integration security test.    |
| Chunk or retrieval quality weakens citations            | Keep retrieval/test fixtures traceable; tune chunk size and overlap from evaluation evidence, not guessed relevance.                 |
| Prompt injection in documents or user input             | Separate instructions and context; ignore document instruction authority; test against known injection patterns.                     |
| Scope exceeds assessment effort                         | Preserve the milestone priority: data/ingestion, analytics, backend/security, RAG, orchestration, UI, then documentation/evaluation. |
| Demo credentials become production credentials          | Clearly mark demo-only configuration and never commit real secrets.                                                                  |
| Time spent on architecture over implementation          | Use one modular monolith, a few explicit provider boundaries, and Docker Compose until scale evidence warrants decomposition.        |

## Handoff

The implementation repository is `pharmsight-mvp`: a separate greenfield FastAPI + PostgreSQL/pgvector + FastAPI-served frontend application, Docker Compose startup, seeded JWT demo authentication, and provider-configurable OpenAI-compatible services.

The first implementation increment must follow the delivery cutline: synthetic tenants/data and seeded roles; Admin upload and status; document RAG with citations; controlled structured analytics; composite routing; a minimal role-aware UI; and automated cross-tenant checks for both documents and sales data. UI polish and optional operational enhancements follow only after this slice passes.
