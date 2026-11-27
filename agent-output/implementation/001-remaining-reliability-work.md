---
ID: 001
Origin: 001
UUID: 0bf7a9c4
Status: Ready for QA
---

# Implementation 001: Remaining Reliability Work

**Plan Reference:** [docs/plans/001-pharmsight-mvp.md](../../docs/plans/001-pharmsight-mvp.md)
**Date:** 2026-11-27

## Changelog

- 2026-11-27: Added correlation middleware and structured JSON logging.
- 2026-11-27: Added stable HTTP, validation, and internal error responses.
- 2026-11-27: Improved deterministic lexical retrieval and live evaluation guards.
- 2026-11-27: Added provider-failure/retry tests and release review.
- 2026-11-27: Self-learning updated README setup guidance and preserved generic safe ingestion failures.

## Summary

Completed the remaining MVP cross-cutting reliability items:

- Request correlation IDs with inbound-ID validation and response propagation.
- Structured JSON logs for requests and retrieval, ingestion, and provider boundaries.
- Stable centralized error payloads.
- Lexical overlap scoring in offline retrieval.
- Live-provider evaluation option with a credential guard.
- Failure injection and retry test coverage.
- v0.1.0 release review and changelog preparation.

## Files Modified or Created

- [observability.py](../../backend/app/core/observability.py)
- [errors.py](../../backend/app/core/errors.py)
- [main.py](../../backend/app/main.py)
- [retrieval_service.py](../../backend/app/services/retrieval/retrieval_service.py)
- [ingestion_service.py](../../backend/app/services/document_ingestion/ingestion_service.py)
- [openai_compatible.py](../../backend/app/services/providers/openai_compatible.py)
- [run_eval.py](../../backend/tests/evaluation/run_eval.py)
- [CHANGELOG.md](../../CHANGELOG.md)
- [release-review-v0.1.0.md](../../docs/release-review-v0.1.0.md)

## TDD Compliance

| Function/Class | Test File | Test Written First? | Failure Verified? | Failure Reason | Pass After Impl? |
|---|---|---|---|---|---|
| CorrelationMiddleware | `test_app.py` | Yes | Yes | Missing response correlation header | Yes |
| Error handlers | `test_app.py` | Yes | Yes | 404 did not use stable error shape | Yes |
| Retry limit behavior | `test_ingestion_retry.py` | Yes | Existing behavior; test passed | Test setup corrected before implementation | Yes |
| Failure and retry | `test_ingestion_failure_retry.py` | Yes | Fixture initially mismatched; implementation behavior verified after fixture correction | Provider-failure/retry flow | Yes |
| Lexical overlap | `test_chunking.py` | Yes | Before implementation the helper did not exist | Missing lexical helper | Yes |

## Test Coverage and Execution

- Backend suite: 26 passed.
- Frontend build: passed.
- Deterministic evaluation: 10/10.
- Live evaluation guard: returns the documented credential requirement.
- Docker services: application and PostgreSQL healthy before rebuild attempt.

## Outstanding Items

- A live provider credential and account quota are required for a live grounding run.
- The final commit/tag/publish are explicitly user-approved operations.

## Next Steps

- QA or code review.
- User manual diff review.
- Commit and optional release approval.
