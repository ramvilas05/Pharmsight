# Pharmsight MVP Implementation Verification

Date: 2026-11-27

## Sources Compared

- [Technical Case Study PDF](/home/computer/Downloads/Pharmsight%20_%20Technical%20Case%20Study.pdf)
- [MVP plan](plans/001-pharmsight-mvp.md)
- [Architecture](architecture/pharmsight-mvp-architecture.md)
- [Database schema](schema.md)
- [Evaluation results](evaluation-results.json)

## Outcome

The repository implements the assessment MVP as a FastAPI, PostgreSQL/pgvector, and React modular monolith. The core requirements are present: tenant-scoped ingestion and RAG, controlled analytics, explicit workflow routing, role-aware UI, Docker startup, tests, and evaluation evidence.

One verification issue was found and fixed. In deterministic/provider-offline mode, weak vector matches could return unrelated documents for an insufficient-information question. Retrieval now requires at least two meaningful deterministic term matches before a chunk is eligible and adds lexical overlap to offline ranking. The representative evaluation subsequently passed 10/10.

The remaining reliability work is implemented: requests carry or generate correlation IDs, request and dependency-boundary events use structured JSON logs, HTTP/validation/internal errors use a stable response shape, live evaluation requires explicit provider credentials, and ingestion failure/retry behavior is covered by focused tests.

## Implementation Approach

1. **Start with the security boundary.**
   Authentication creates a tenant and role context in [auth.py](../backend/app/api/dependencies/auth.py). JWT handling is in [jwt.py](../backend/app/auth/jwt.py). Admin checks are in [policies.py](../backend/app/auth/policies.py).

2. **Create repeatable data and database foundations.**
   Migrations define tenants, users, documents, chunks, embeddings, sales records, conversations, and jobs in [001_foundation.py](../backend/app/db/migrations/versions/001_foundation.py). [seed_all.py](../backend/app/db/seeds/seed_all.py) seeds two tenants, 600 sales records per tenant, and five required document categories. [002_raw_text_and_messages.py](../backend/app/db/migrations/versions/002_raw_text_and_messages.py) adds raw document text and message evidence.

3. **Ingest document evidence.**
   Uploads enter [documents.py](../backend/app/api/routes/documents.py). [ingestion_service.py](../backend/app/services/document_ingestion/ingestion_service.py) extracts text, hashes content, detects duplicates, creates overlap chunks, generates embeddings, and persists pgvector rows. Processing states and bounded retries are stored in ingestion jobs.

4. **Retrieve only authorized evidence.**
   [retrieval_service.py](../backend/app/services/retrieval/retrieval_service.py) filters tenant and document conditions before returning top matching chunks. [rag_service.py](../backend/app/services/rag/rag_service.py) distinguishes evidence from instructions, rejects injection attempts, and explicitly reports insufficient evidence.

5. **Calculate structured metrics through fixed tools.**
   [tools.py](../backend/app/services/analytics/tools.py) exposes only five operations. [sales.py](../backend/app/db/repositories/sales.py) uses parameterized SQL and tenant predicates. LLM-generated SQL is not used. Input allowlists and typed evidence are in [parameter_validation.py](../backend/app/services/analytics/parameter_validation.py).

6. **Route and consolidate a question.**
   [route_parser.py](../backend/app/services/routing/route_parser.py) selects document, analytics, combined, clarification, or rejection behavior. [orchestrator.py](../backend/app/services/routing/orchestrator.py) runs one or both evidence branches and separates measured values, document-supported findings, hypotheses, and partial failures.

7. **Persist and present conversation evidence.**
   [conversations.py](../backend/app/api/routes/conversations.py) creates tenant/user-scoped conversations and stores user and assistant messages. [App.jsx](../frontend/src/App.jsx) provides login, role-aware document actions, chat, status/loading/error states, citations, and analytics evidence.

8. **Verify from deterministic data and tests.**
   The provider factory supports deterministic embeddings and synthesis for offline tests or OpenAI-compatible providers. The evaluation runner in [run_eval.py](../backend/tests/evaluation/run_eval.py) executes ten representative questions and writes the baseline report.

9. **Add operational reliability boundaries.**
   [observability.py](../backend/app/core/observability.py) adds correlation middleware and structured JSON logs. [errors.py](../backend/app/core/errors.py) centralizes HTTP, validation, and internal exception responses.

## Technical Case Study Cross-Check

| Requirement | Implementation | Verification |
|---|---|---|
| Synthetic sales data: at least 1,000 records | 600 rows for each of two tenants; 1,200 total | Seeded-data integration test passes |
| Five synthetic document categories | Market research, competitor intelligence, product performance, industry updates, commercial strategy | Category and seed tests pass |
| Upload and text extraction | PDF, TXT, and Markdown extraction in [extraction.py](../backend/app/services/document_ingestion/extraction.py) | Upload route and extraction unit coverage |
| Chunking and embeddings | Overlap chunks in [chunking.py](../backend/app/services/document_ingestion/chunking.py); provider-backed vectors in ingestion | Chunk test passes |
| pgvector storage | 1536-dimension vector model and migration | pgvector container and health check pass |
| Duplicate detection | Tenant-local SHA-256 content hash | Implemented in ingestion and repository |
| Processing status and retry | Queued, processing, completed, and failed states; retry route | API and data model present |
| Tenant-scoped RAG | Tenant predicates on embeddings, chunks, and documents | Tenant isolation test passes |
| Source references | Document, filename, chunk, ordinal, excerpt, and score | Evaluation citation checks pass |
| Insufficient evidence | RAG and retrieval return an explicit limitation | Mars test passes after fallback fix |
| Prompt-injection handling | Route and RAG injection markers plus untrusted-document prompt rules | Evaluation checks pass |
| Controlled analytics | Five allowlisted operations and parameterized repositories | 26-test suite passes |
| Numeric traceability | Metric definition, formula, parameters, and source rows | Analytics schema and evidence implemented |
| Combined workflow | Measured performance, cited findings, hypotheses, partial-failure fields | Combined evaluation passes |
| Admin/Business roles | JWT context and reusable role checks | Authorization unit/test coverage passes |
| Cross-tenant isolation | Tenant scoping at routes, repositories, retrieval, and analytics | Security tests pass |
| React interface | Upload/status and chat/evidence presentation | Production build passes |
| Docker execution | Compose starts PostgreSQL/pgvector and FastAPI | Both services running and app healthy |
| API documentation | FastAPI OpenAPI UI | `/docs` and `/openapi.json` available |
| Evaluation set | Ten questions across all required categories | 10/10 in baseline report |

## Milestone Cross-Check

| Milestone | Status | Evidence |
|---|---|---|
| 1. Foundation and Synthetic Data | Complete | Docker, migrations, seeds, JWT, tenant context, 1,200 sales rows |
| 2. Document Ingestion | Complete | Upload, extraction, deduplication, chunking, embeddings, status, retry |
| 3. Retrieval-Augmented Generation | Complete | Tenant-scoped retrieval, references, insufficient evidence, injection resistance |
| 4. Controlled Structured Analytics | Complete | Five typed tools, allowlists, row traceability, parameterized queries |
| 5. Workflow Orchestration | Complete | Five route types, combined evidence, hypotheses, partial-failure handling |
| 6. Conversational Web Interface | Complete | Login, upload/status, chat, citations, analytics, loading/error states |
| 7. Security, Reliability, Operations | Complete | Tenant/role controls, health, secret configuration, correlation IDs, structured logs, stable errors, and retry/failure coverage |
| 8. Evaluation, Documentation, Release | Release candidate complete; manual approval pending | Evaluation, architecture, schema, README, API, tests, changelog, and release checklist; live-provider run and user release approval remain external |

## Runtime and Data Flow

```text
Login
  -> JWT identifies user, tenant, and role
  -> request context applies tenant scope

Document upload
  -> supported-format extraction
  -> SHA-256 deduplication
  -> overlap chunks
  -> embedding provider
  -> pgvector + chunk metadata
  -> processing status and retry state

Question
  -> route parser
  -> rejection / clarification / document / analytics / combined
  -> tenant-scoped retrieval or allowlisted analytics
  -> evidence-backed response
  -> persisted conversation message
  -> UI citation/analytics rendering
```

Authorization is derived from the authenticated context. It is not accepted from a caller-controlled tenant parameter.

## Verification Results

Executed:

```bash
cd backend
uv run pytest -q
```

Result: 26 tests passed.

```bash
cd frontend
npm run build
```

Result: React production build passed.

```bash
cd backend
uv run python -m tests.evaluation.run_eval
```

Result: 10/10 representative questions passed.

```bash
docker compose ps
curl -fsS http://127.0.0.1:8000/api/health
```

Result: PostgreSQL and application containers are healthy; the health endpoint returns `{"status":"ready","service":"pharmsight"}`.

OpenAPI returned successfully from `/openapi.json`.

All Python files touched for the remaining reliability work pass Ruff formatting and lint checks. The full repository still contains unrelated pre-existing line-length/import findings in older source and test files.

The live-provider evaluation command is implemented and verified to stop clearly when provider credentials are absent:

```bash
cd backend
uv run python -m tests.evaluation.run_eval --live
```

Running `--live` requires `PROVIDER_MODE=openai` and `OPENAI_API_KEY`.

## Remaining Work

- Run `uv run python -m tests.evaluation.run_eval --live` with an approved live provider credential and record the provider-specific grounding results.
- Complete user manual review and explicit commit/release approval before tagging v0.1.0.

## Engineering Notes

- pgvector was selected because tenant metadata, relational records, and vectors can share PostgreSQL, reducing infrastructure for the MVP.
- Chunking uses 800-character content windows with 120-character overlap.
- Deterministic embeddings permit local tests without credentials; OpenAI-compatible embeddings and chat remain provider-injectable.
- The explicit orchestrator is sufficient for the bounded route classes. Independent agents would add state and coordination without improving this MVP.
