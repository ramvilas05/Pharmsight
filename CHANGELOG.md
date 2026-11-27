# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Added
- Request correlation IDs and JSON structured request/dependency logs.
- Stable FastAPI HTTP, validation, and internal error response shapes.
- Lexical scoring for deterministic offline retrieval.
- Live-provider evaluation mode with credential guard.
- Failure/recovery and retry-limit tests.
- v0.1.0 release review checklist.

### Fixed
- Deterministic retrieval can no longer return unrelated documents for insufficient-evidence questions.

## [0.1.0] - 2026-11-27

### Added
- Tenant-aware FastAPI backend with JWT authentication and Admin/Business roles.
- PostgreSQL/pgvector document ingestion and retrieval.
- Controlled sales analytics tools.
- Explicit document, analytics, combined, clarification, and rejection routing.
- React conversation and document interface.
- Docker Compose startup, seed data, API documentation, evaluation, and tests.
