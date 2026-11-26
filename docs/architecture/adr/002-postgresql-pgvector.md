# ADR-002: PostgreSQL and pgvector as the Unified Store

## Status

Proposed

## Context

The application needs relational tenant metadata, sales data, conversations, document/chunk metadata, and vector retrieval. The specification prefers pgvector to reduce infrastructure.

## Decision

Use PostgreSQL for all persistence, including pgvector embeddings. Do not introduce a separate vector database or distributed storage service.

## Consequences

### Positive

- Tenant metadata and vectors remain in the same database.
- Repositories can enforce tenant predicates.
- Transactions and migrations cover the core application data.
- Docker setup remains small.

### Negative

- PostgreSQL/pgvector setup and image availability add startup constraints.
- Vector indexing and large-scale retrieval may require tuning later.

### Neutral

- The first implementation uses a modest synthetic corpus and basic indexed similarity retrieval.

## Alternatives Considered

1. ChromaDB: rejected because the authoritative architecture requires PostgreSQL/pgvector.
2. Separate vector service: rejected until measured MVP needs justify it.
3. External managed database: rejected for the local assessment unless explicitly configured later.

## Related

- [Pharmsight MVP Architecture](../pharmsight-mvp-architecture.md)
