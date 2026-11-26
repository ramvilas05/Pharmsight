# Pharmsight MVP Product Roadmap

**Status:** Active

**Target Release:** v0.1.0

**Authoritative Specification:** [001-pharmsight-mvp.md](../../../docs/plans/001-pharmsight-mvp.md)

**Change Log**

- 2026-11-26: Created the initial v0.1.0 roadmap from the authoritative specification.

## Vision

As a pharmaceutical business user, I want secure, traceable retrieval and analysis across enterprise documents and sales data, so that I can make faster and better-informed commercial decisions.

Pharmsight is a demonstrable vertical-slice application, not a general-purpose chatbot. The roadmap prioritizes tenant isolation, numerical correctness, source traceability, and a working Docker demonstration before UI polish or optional operational improvements.

## Delivery Principle

Build the secure vertical slice in this order:

1. Runnable tenant-aware foundation
2. Document evidence
3. Numerical evidence
4. Combined evidence and routing
5. Essential demonstration UI
6. Security and operations hardening
7. Evaluation and release proof

Do not substitute UI polish or optional infrastructure for missing tenant isolation, deterministic analytics, or citation grounding.

## Release: v0.1.0

### Milestone 1: Foundation and Synthetic Data

**Priority:** P0

**Status:** Ready for planning

**Sequence:** First

**User story:** As an administrator or business user, I want a repeatable authenticated demo environment with realistic tenant data, so that every evidence feature starts from an isolated and valid foundation.

**Smaller increments:**

1. Backend, React static-build, Docker, environment, migration, and test structure.
2. Tenant-aware schema and migration for tenants, users, roles, documents, chunks, embeddings, sales, jobs, and conversations.
3. Repeatable idempotent seed for two tenants and role-specific identities.
4. At least 1,000 valid sales records across the required dimensions.
5. Five categorized synthetic documents and minimal document metadata.
6. Authentication, tenant context, reusable Admin authorization, and environment/startup configuration.
7. Docker startup, migrations, seed, health, API documentation, and static frontend smoke test.

**Dependencies:** None.

**Can be parallelized:** Repository structure and test setup can begin immediately. Schema/contracts should precede seed and authentication tasks.

**Critical path:** Schema -> seed -> authentication context -> Docker startup.

**Security gates:**

- Tenant identity comes only from authenticated request context.
- Every tenant-owned record has required tenant ownership.
- Admin checks are reusable and tested before protected endpoints exist.
- Secrets are environment inputs and are absent from logs and responses.

**Completion criteria:**

- A clean Docker Compose startup seeds two isolated tenants and all required demo data.
- At least 1,000 sales records pass independent validation.
- All five document categories exist with tenant-owned metadata.
- Both demo roles authenticate.
- Cross-tenant and role tests pass.
- Configuration can be overridden through environment variables.

### Milestone 2: Document Ingestion and Knowledge Management

**Priority:** P0

**Status:** Planned after Milestone 1

**Sequence:** Sequential after Milestone 1

**User story:** As an administrator, I want to upload and process authorized documents with visible status and duplicate protection, so that only traceable, indexed evidence is available to users.

**Smaller increments:**

1. Admin upload and document-management API contracts.
2. PDF/TXT/Markdown extraction with unsupported-format handling.
3. Chunk generation with bounded overlap and chunk metadata.
4. Injectable embedding provider and pgvector persistence.
5. Duplicate content identity and no-op handling.
6. Queued, processing, completed, failed, and retry states.
7. Tenant-scoped document and processing APIs.

**Dependencies:** Milestone 1.

**Can be parallelized:** API contract tests, extraction/chunk unit tests, and duplicate detection can proceed independently after the schema is fixed. Provider and pgvector integration should join only after the contracts are stable.

**Critical path:** Upload contract -> extraction -> chunking -> embedding -> status/query.

**Security gates:**

- Every processing job and document operation requires Admin role and authenticated tenant context.
- Duplicate detection is tenant-aware.
- Processing results exclude secrets and tenant data from failure details.
- Retrieval does not begin until tenant and document ownership predicates are available.

**Completion criteria:**

- Supported uploads complete and expose processing status.
- Unsupported uploads return a stable predictable error.
- Duplicate uploads do not create duplicate indexed content.
- Simulated failure can be retried successfully.
- Chunk and document metadata remain queryable within the owning tenant.

### Milestone 3: Retrieval-Augmented Generation

**Priority:** P0

**Status:** Planned after Milestone 2

**Sequence:** Sequential after Milestone 2

**User story:** As a business user, I want answers grounded in retrieved tenant documents with verifiable citations, so that I can distinguish evidence from unsupported claims.

**Smaller increments:**

1. Tenant-scoped vector retrieval and metadata filters.
2. Retrieved document/chunk response contract.
3. Evidence, user instruction, and untrusted-document prompt boundaries.
4. Insufficient-evidence response behavior.
5. Prompt-injection handling.
6. Double tenant authorization: predicates before retrieval and validation after retrieval.

**Dependencies:** Milestone 2.

**Can be parallelized:** Prompt templates and insufficiency behavior can be designed independently. Retrieval integration and tenant-isolation tests should be joined only after the document/chunk contracts exist.

**Critical path:** Tenant-filtered retrieval -> citation contract -> grounding prompt -> isolation verification.

**Security gates:**

- Tenant predicates are applied before vector similarity.
- Retrieved chunks are checked against tenant ownership before response assembly.
- Document text cannot override system instructions.
- Insufficient evidence never becomes a fabricated factual answer.

**Completion criteria:**

- Representative document questions return relevant, reproducible citations.
- Insufficient-information questions produce an explicit evidence limitation.
- Injection fixtures cannot override instructions or expose another tenant.
- Tenant B cannot retrieve Tenant A chunks.
- Citation and retrieval behavior is reproducible for the same evaluation input.

### Milestone 4: Controlled Structured Analytics

**Priority:** P0

**Status:** Ready for implementation after Milestone 1

**Sequence:** Can begin independently after Milestone 1, but must be complete before Milestone 5

**User story:** As a business user, I want accurate answers for a limited set of sales questions, so that decisions are based on verifiable calculations rather than generated SQL.

**Smaller increments:**

1. Typed contracts for highest growth and underperforming geographies.
2. Typed contracts for month-on-month revenue and top market share.
3. Typed contract for therapeutic-area comparison.
4. Allowlisted parameter validation and result limits.
5. Tenant-scoped parameterized repositories and read-only execution.
6. Metric definitions, source aggregates, and reproducible calculation evidence.

**Dependencies:** Milestone 1.

**Can be parallelized:** Milestones 2 and 3 may proceed alongside Milestone 4 after the schema and seed are stable. The five analytics functions can be developed in independent vertical slices.

**Critical path:** Seed validation -> typed contracts -> parameterized repository -> independent recomputation.

**Security gates:**

- No raw SQL or LLM-generated SQL endpoint.
- Every analytics query is parameterized and tenant scoped.
- Unsupported products, geographies, periods, therapeutic areas, and limits are rejected.
- Read-only transactions are used.

**Completion criteria:**

- All five declared analytics operations execute through typed tools.
- Independent recomputation matches source records and database aggregates.
- Invalid and ambiguous inputs have stable rejection behavior.
- Results include enough evidence to reproduce calculations.
- Cross-tenant sales access is denied.

### Milestone 5: Workflow Orchestration

**Priority:** P0

**Status:** Planned after Milestones 2, 3, and 4

**Sequence:** Sequential integration milestone

**User story:** As a business user, I want one query routed to the correct document, sales, or combined workflow, so that I receive the right evidence without unsafe or misleading behavior.

**Smaller increments:**

1. Validated route contract: document, structured, combined, clarification, and rejection.
2. Route parser and predictable routing tests.
3. Document branch integration.
4. Analytics branch integration.
5. Combined evidence assembly.
6. Hypothesis labeling and partial-failure behavior.

**Dependencies:** Milestones 2, 3, and 4.

**Can be parallelized:** Route contract tests and degraded-behavior fixtures can be prepared before branches are available. No independent production development should bypass either evidence branch.

**Critical path:** Structured route -> authorized branch execution -> evidence merge -> final response contract.

**Security gates:**

- Rejected queries execute neither retrieval nor analytics.
- Clarification and unsupported paths terminate without unsafe tool selection.
- Branch authorization remains unchanged after routing.
- Partial failure never silently ommits the failed evidence type.

**Completion criteria:**

- Representative queries exercise all five route classes.
- Composite answers separate measured facts, cited document claims, and hypotheses.
- Ambiguous analytical dimensions trigger clarification.
- One failed branch produces explicit degradation when the other branch succeeds.

### Milestone 6: Conversational Web Interface

**Priority:** P1

**Status:** Planned after core workflows

**Sequence:** Sequential after Milestone 5

**User story:** As an administrator or business user, I want one simple interface for login, document processing, and traceable answers, so that the MVP can be demonstrated end to end.

**Smaller increments:**

1. Login and role-aware navigation shell.
2. Admin upload and status screen.
3. Chat submission, history, loading, retry, empty, and error states.
4. Distinct citation and structured-evidence rendering.
5. Unauthorized and no-success states.
6. Desktop and narrow-viewport keyboard/layout verification.

**Dependencies:** Milestones 2, 3, 4, and 5.

**Can be parallelized:** Static shell, navigation, and non-data presentation components can begin after Milestone 1, but they must integrate only after the API contracts are stable. Avoid building speculative UI branches for unimplemented workflows.

**Critical path:** API contract stability -> authenticated shell -> upload/status -> chat/evidence rendering.

**Security gates:**

- Unauthorized controls are hidden or visibly rejected.
- Business Users cannot initiate Admin upload operations.
- UI never exposes raw documents or evidence outside authenticated tenant context.
- Loading and error states do not reveal secrets or internal payloads.

**Completion criteria:**

- A user can log in, upload, observe status, and query a completed document.
- Document, structured, and composite questions are usable.
- Citations and analytical evidence are visible and distinguishable.
- Login, role, loading, empty, error, and unauthorized states exist.
- Desktop and narrow viewports remain usable at basic accessibility levels.

### Milestone 7: Security, Reliability, and Operations

**Priority:** P0

**Status:** Pre-release hardening

**Sequence:** Sequential before release, after core UI

**User story:** As an MVP operator or assessor, I want consistent authorization, safe logs, stable errors, and clear readiness, so that demo setup and cross-tenant behavior are trustworthy.

**Smaller increments:**

1. End-to-end role and tenant audit across every API and repository.
2. Centralized request validation and error shape.
3. Secret-safe configuration and response/log boundaries.
4. Correlation IDs and dependency boundary events.
5. Outcome classification for auth, ingestion, retrieval, analytics, and orchestration.
6. Docker health and repeatable startup verification.

**Dependencies:** Milestones 1–6.

**Can be parallelized:** Centralized errors, secret/log audit, and health work can proceed alongside feature implementation, but cross-boundary enforcement must be re-audited after every milestone.

**Critical path:** Tenant/auth audit -> centralized errors/logging -> health/readiness -> cross-tenant verification.

**Security gates:**

- Admin-only actions reject Business Users.
- Tenant-isolation tests pass for documents and sales records.
- Logs contain correlation/state data but no credentials or raw sensitive payloads.
- Centralized error responses have stable shapes.

**Completion criteria:**

- No known role or tenant boundary gap.
- Health distinguishes configuration, database, migration, vector, and provider readiness.
- Startup logs and errors are secret safe.
- Docker restart, migration, and seed behavior is repeatable.

### Milestone 8: Evaluation, Documentation, and Release

**Priority:** P0

**Status:** Final milestone

**Sequence:** Last

**User story:** As an assessor, I want reproducible setup, evaluation evidence, and consistent release metadata, so that the MVP can be reviewed without hidden dependencies.

**Smaller increments:**

1. Prepare at least 10 evaluation questions across required categories.
2. Add a repeatable evaluation runner and baseline report.
3. Create architecture and database artifacts.
4. Complete README, credentials, seed, API, Docker, and limitation documentation.
5. Verify clean startup and API/UI walkthrough.
6. Verify version/changelog/test consistency for v0.1.0.
7. Obtain manual user approval before commit/tag.

**Dependencies:** Milestones 1–7.

**Can be parallelized:** Evaluation fixtures, architecture/database artifacts, and README sections can be drafted during final feature stabilization. Release verification must remain last.

**Critical path:** Stable vertical slice -> evaluation fixtures -> baseline report -> clean-machine proof -> manual release approval.

**Security gates:**

- Evaluation includes unauthorized and prompt-injection cases.
- Baseline reporting excludes credentials and sensitive data.
- Cross-tenant denial remains represented in final test evidence.

**Completion criteria:**

- At least 10 representative questions are reproducible.
- Baseline route, references, limitations, and pass/fail results are available.
- Architecture and database artifacts match the implementation.
- Fresh Docker setup succeeds from documented instructions.
- API docs, seed data, tests, and demo credentials are available.
- v0.1.0 metadata is consistent only after manual approval.

## Dependency Map

```mermaid
flowchart LR
    M1[1. Foundation and Data] --> M2[2. Document Ingestion]
    M1 --> M4[4. Structured Analytics]
    M2 --> M3[3. RAG]
    M2 --> M5[5. Workflow Orchestration]
    M3 --> M5
    M4 --> M5
    M5 --> M6[6. Web Interface]
    M1 --> M6
    M1 --> M7[7. Security and Operations]
    M2 --> M7
    M3 --> M7
    M4 --> M7
    M5 --> M7
    M6 --> M7
    M7 --> M8[8. Evaluation and Release]
```

## Sequential versus Parallel Development

### Sequential Critical Path

1. Milestone 1 is mandatory before tenant-scoped ingestion or analytics.
2. Milestone 2 precedes document ingestion completion and Milestone 3.
3. Milestone 3 plus Milestone 4 feed Milestone 5.
4. Milestone 5 feeds the final feature behavior for Milestone 6.
5. Milestones 1–6 feed Milestone 7 hardening.
6. Milestone 7 feeds final Milestone 8 release proof.

### Independent Workstreams

After Milestone 1, development may proceed in these bounded parallel tracks:

- Document ingestion and RAG track: Milestones 2 and 3.
- Analytics track: Milestone 4.
- Documentation, test scaffolding, and static frontend shell track: only as long as they do not outpace API contracts.

Do not begin Milestone 5 until the contract outputs of both Milestones 3 and 4 are stable.

## 6–8 Hour Risk Management

### Highest-Risk Items

| Risk | Impact | Mitigation |
|---|---|---|
| Docker, pgvector, or migration setup consumes the cutline | Blocks all tenant and evidence work | Keep one app container, PostgreSQL/pgvector only, and fixed seed startup |
| Provider availability or quota limits | Blocks embeddings and synthesis demos | Inject providers and rely on deterministic fixtures for local tests |
| Cross-tenant leakage discovered late | Blocks release | Add tenant and role tests in Milestone 1 and re-run after each milestone |
| Retrieval quality delays | Reduces citation credibility | Start with traceable small-to-medium chunks and tune only against the evaluation set |
| Analytics scope expands | Threatens numerical correctness | Implement only the five declared operations |
| UI work starts too early | Crowds out security and evidence behavior | Build only the static shell until Milestones 2–5 are stable |
| Prompt-injection handling is handled by prompt text alone | Unsafe document instructions may be treated as authority | Separate system/user/document boundaries and test known injection patterns |
| Scope becomes production-ready infrastructure | Eliminates vertical-slice margin | Defer Kubernetes, enterprise SSO, separate services, workers, and visual polish |

### Cutline Recommendation

At the 6-hour mark, completion order should be:

1. Milestone 1 foundation and tenant security.
2. Minimum upload/index/status and cited RAG vertical slice.
3. The five analytics operations.
4. Combined routing.
5. Minimal UI and cross-tenant tests.

Documentation and 10-plus evaluation questions should follow only after the core vertical slice is demonstrable. UI polish and operational observability are explicitly deferred if the cutline is exceeded.

## Critical-Path Tasks

1. Tenant-aware schema and migrations.
2. Idempotent seed and demo identity setup.
3. Authenticated tenant context and role checks.
4. Document processing and tenant-scoped chunk storage.
5. Tenant-filtered retrieval and citation contract.
6. Typed, allowlisted analytics tools.
7. Explicit route orchestration.
8. Cross-tenant and role security verification.
9. Minimal UI integration.
10. Clean Docker startup and evaluation/release proof.

## Security Gates

The release is blocked if any of these gates fail:

- Tenant identity can be caller controlled.
- A tenant-owned record lacks enforceable tenant ownership.
- Role checks are bypassed.
- Cross-tenant document or sales data is accessible.
- Raw SQL or an LLM-generated SQL path exists.
- Retrieved document instructions override system instructions.
- Secrets or raw sensitive payloads appear in logs or responses.
- A failed evidence branch is silently omitted.

## Recommended Next Skill Invocation

Invoke `architect` before implementation of each milestone or at least before planning the first three milestones. Use `architecture-patterns` for any ADR required by a dependency, provider boundary, module boundary, or persistence decision.

Then invoke `plan-and-critique` for Sprint/Milestone 1 and other medium, implementation-ready increments. Use separate `planner` then `critic` for larger formal milestones or if the combined critique finds contested scope.

Implementation may begin only after the relevant plan is approved. For the first implementation increment, invoke `implementer` for Milestone 1, with `testing-patterns` and `engineering-standards` enforced.
