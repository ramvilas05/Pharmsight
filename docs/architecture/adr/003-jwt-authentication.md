# ADR-003: JWT Authentication for the MVP

## Status

Proposed

## Context

The MVP requires Admin and Business User identities, tenant isolation, demo credentials, and FastAPI-authenticated React requests.

## Decision

Use short-lived signed JWT bearer tokens. Seed demo users and tenants through migrations/startup tooling. Revalidate active user, tenant, and role for security-sensitive operations.

## Consequences

### Positive

- Stateless and simple for Docker demonstration.
- Compatible with FastAPI dependency injection.
- No server-side session schema or cookie configuration is required.

### Negative

- Revocation and refresh require additional behavior.
- Claims must be validated and considered less authoritative than current database state.
- JWT leakage can permit access until expiry.

### Neutral

- Demo JWT configuration and credentials are clearly marked demo-only.

## Alternatives Considered

1. Server-side sessions: rejected as unnecessary infrastructure for the MVP.
2. Enterprise SSO: explicitly outside scope.
3. API keys: rejected because they do not model individual users or roles clearly.

## Related

- [Pharmsight MVP Architecture](../pharmsight-mvp-architecture.md)
