---
ID: 003
Origin: 003
UUID: 14b6a2cc
Status: OPEN
Artifact: agent-output/planning/003-milestone-1-foundation.md
---

# Critique 003: Milestone 1 Foundation Plan

**Status:** ADDRESSED

**Changelog**

- 2026-11-26: Created initial plan critique.
- 2026-11-26: Reviewed the revised plan and marked the implementation blockers addressed.

## Value Statement Assessment

The plan has a clear user, desired value, and verifiable outcome. The "so that" clause is preserved.

## Architectural Alignment

The plan is aligned with the modular monolith, FastAPI, React static assets, PostgreSQL/pgvector, JWT, and explicit routing constraints. It does not introduce infrastructure beyond Docker Compose.

## Scope Assessment

The scope is appropriate for Milestone 1. It stops before ingestion, RAG, analytics, routing, and chat. It retains all required security foundation work.

## Findings

### C1: Dependency pinning must be explicit

- **Severity:** HIGH
- **Status:** ADDRESSED
- **Location:** Task 1
- **Description:** The plan permits pinning implementation choices but does not define a lockfile gate.
- **Impact:** Drift in Python or Node dependencies can make setup and tests unreliable.
- **Recommendation:** Require `uv.lock` and a committed frontend lockfile before Milestone 1 acceptance. Add lockfile verification to Docker startup.

### C2: Migration and pgvector availability must be proven

- **Severity:** HIGH
- **Status:** ADDRESSED
- **Location:** Tasks 3 and 10
- **Description:** pgvector is required but a specific PostgreSQL/pgvector image is not selected.
- **Impact:** Docker startup and migrations may fail late.
- **Recommendation:** Select a stable documented image during implementation setup and verify the extension before migrations. Do not replace pgvector with an additional service.

### C3: JWT claim revalidation must be explicit

- **Severity:** HIGH
- **Status:** ADDRESSED
- **Location:** Task 8
- **Description:** The plan states database revalidation but does not require a repeated active-user check on every security-sensitive request.
- **Impact:** Token claims could become stale after role or tenant changes.
- **Recommendation:** Require protected dependencies to load the current user, tenant, and role from the database for sensitive operations.

### C4: Seed distribution needs to be fixed

- **Severity:** MEDIUM
- **Status:** ADDRESSED
- **Location:** Tasks 5 and 7
- **Description:** The plan allows sales records to be split "consistently" but not which tenant owns fixtures.
- **Impact:** Later cross-tenant tests could be ambiguous.
- **Recommendation:** Seed explicit Tenant A and Tenant B sales fixture sets and document the split.

### C5: Synthetic document metadata may not satisfy later ingestion replay

- **Severity:** MEDIUM
- **Status:** ADDRESSED
- **Location:** Task 6
- **Description:** Metadata-only records may need source file identity for later extraction.
- **Impact:** Milestone 2 may require re-seeding or document fixture format changes.
- **Recommendation:** Include stable source filename/type/category/content-hash fields now, but defer file extraction and vectors.

### C6: Conversation and evidence entities are not required by Milestone 1

- **Severity:** MEDIUM
- **Status:** ADDRESSED
- **Location:** Task 3
- **Description:** Defining future conversation/evidence entities in the foundation migration could introduce speculative schema.
- **Impact:** Unnecessary complexity and migration changes.
- **Recommendation:** Implement Tenant, User, Role, Document, Chunk, Embedding, SalesRecord, and IngestionJob only. Add conversation and evidence tables in the milestone that uses them.

## Technical Debt Risks

- Re-seeding should be idempotent and separately testable from migrations.
- Password policy and JWT secret defaults must remain demo-safe.
- Tenant foreign-key consistency should be enforced without caller-controlled tenant fields.
- Frontend static build paths should be settled before Docker image assembly.

## Resolved in the Revised Plan

- Dependency locks are acceptance gates.
- A stable pgvector PostgreSQL image and extension readiness are required.
- JWT current-user, tenant, and role revalidation is required.
- Tenant A/B sales distribution is explicit.
- Document fixtures include source identity and content-hash fields.
- Conversation remains a minimal foundation contract; message/evidence tables and APIs stay deferred.

## Recommendations

1. Address C6 before implementation; avoid speculative conversation/evidence schema.
2. Pin dependencies and lockfiles.
3. Select and verify the pgvector PostgreSQL image.
4. Require database revalidation of JWT identity.
5. Define Tenant A/B fixture distribution.
6. Proceed only after C1–C5 are accepted or explicitly deferred; C6 should be resolved to keep Milestone 1 lean.

## Verdict

**APPROVED WITH CHANGES**

The revised plan is executable and aligned. It addresses dependency locking, pgvector startup, JWT revalidation, seed distribution, replayable document metadata, and YAGNI by limiting conversation work to a foundation contract. Implementer may proceed after the explicit package/image and demo credential choices are made locally.
