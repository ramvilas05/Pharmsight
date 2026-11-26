                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    # ADR-001: Modular Monolith with FastAPI and React Static Assets

## Status

Proposed

## Context

The MVP requires authentication, document ingestion, RAG, analytics, routing, a conversational UI, Docker execution, and assessment documentation within a 6–8-hour delivery target.

## Decision

Use one FastAPI modular monolith and one React static build served by FastAPI. Docker Compose will run one application service and PostgreSQL/pgvector.

## Consequences

### Positive

- Lowest operational complexity.
- Clear module boundaries without network boundaries.
- Fast local startup and assessment demonstration.
- Shared tenant and authorization context.

### Negative

- The application cannot scale document and API workloads independently.
- Large modules require discipline to avoid a monolithic architecture drift.

### Neutral

- Explicit modules can be extracted later if measured requirements justify decomposition.

## Alternatives Considered

1. Microservices: rejected because it adds orchestration, deployment, network, and data-consistency cost.
2. Separate frontend container: rejected because FastAPI static serving satisfies the MVP and reduces Compose complexity.
3. Multi-agent framework: rejected because explicit routing and typed tools are more deterministic and sufficient.

## Related

- [Pharmsight MVP Architecture](../pharmsight-mvp-architecture.md)
