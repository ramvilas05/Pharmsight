# ADR-004: Explicit Routing and Allowlisted Analytics

## Status

Proposed

## Context

Pharmsight needs document, sales, combined, clarification, and rejection workflows while preserving deterministic authorization and numerical correctness.

## Decision

Use an explicit orchestrator and a closed set of typed analytics operations. LLM output may classify routes, but only validated route values can invoke documented branches. Database access remains parameterized and repository-mediated.

## Consequences

### Positive

- Rejected and unsupported queries cannot execute evidence tools.
- Analytics values remain independently reproducible.
- Tenant and role checks remain in application boundaries rather than model instructions.

### Negative

- Unsupported question types require clarification or rejection.
- The router has to grow with future allowlisted operations.

### Neutral

- This is intentionally a bounded workflow, not a general agent framework.

## Alternatives Considered

1. Multi-agent framework: rejected as unnecessary for the MVP and incompatible with deterministic boundaries.
2. LLM-generated SQL: rejected because it weakens numerical correctness and SQL safety.
3. Freeform tool calling: rejected because it lacks a closed evidence and parameter contract.

## Related

- [Pharmsight MVP Architecture](../pharmsight-mvp-architecture.md)
