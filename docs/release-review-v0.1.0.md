# Pharmsight v0.1.0 Release Review

Date: 2026-11-27
Status: Ready for manual review; not tagged or published

## Version Consistency

| File | Version |
|---|---|
| `backend/pyproject.toml` | 0.1.0 |
| `frontend/package.json` | 0.1.0 |
| `backend/app/main.py` | 0.1.0 |
| `CHANGELOG.md` | 0.1.0 |

## Verification

- Backend: 26 tests passed.
- Frontend: production build passed.
- Evaluation: 10/10 deterministic questions passed.
- Live evaluation: correctly exits with a clear credential-mode error until live provider configuration is supplied.
- Docker: existing application and PostgreSQL containers were healthy.
- OpenAPI: `/openapi.json` and `/docs` available.
- Cross-tenant and role security tests pass.

## Release Checklist

- [x] Version references agree.
- [x] Test suite passes.
- [x] Frontend build passes.
- [x] Evaluation baseline is recorded.
- [x] Secrets remain environment-driven.
- [x] No provider credentials are committed.
- [ ] User manually reviews the diff.
- [ ] User explicitly approves the git commit.
- [ ] User explicitly approves tagging and publishing.

Do not create a git tag or publish until the user completes the manual review and approval items.
