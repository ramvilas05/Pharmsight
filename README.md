# Pharmsight MVP

Implementation verification and the PDF/plan cross-check are documented in
[docs/implementation-verification.md](docs/implementation-verification.md).

AI-powered pharma intelligence demo: tenant-scoped document RAG, allowlisted sales analytics, and an explicit query router. FastAPI serves the API and the React build. PostgreSQL with pgvector stores relational data and embeddings.

## Setup

Copy `.env.example` to `.env`. Demo passwords live only in environment variables. Do not commit real credentials.

Default `PROVIDER_MODE=deterministic` runs without an OpenAI key. Set `PROVIDER_MODE=openai` and `OPENAI_API_KEY` to call a compatible embeddings and chat API. The default embedding model name is `text-embedding-3-small`.

```bash
docker compose up --build
```

Compose starts `pgvector/pgvector:pg16`, applies migrations, and seeds two tenants before the API listens on port 8000.

Local development:

```bash
cd backend
uv sync
uv run alembic upgrade head
uv run python -m app.db.seeds
uv run uvicorn app.main:app --reload
```

```bash
cd frontend
npm ci
npm run dev
```

OpenAPI is at `http://127.0.0.1:8000/docs`.

## Demo identities

| Tenant | Admin | Business user |
|---|---|---|
| Tenant A | `tenant-a-admin` | `tenant-a-user` |
| Tenant B | `tenant-b-admin` | `tenant-b-user` |

Passwords are `DEMO_PASSWORD_*` values from `.env`.

## What the app does

- Admin upload of PDF, TXT, or Markdown, with status, content-hash dedupe, and bounded retry
- Seeded market research, competitor, performance, industry, and strategy documents, chunked and embedded per tenant
- Questions API routes to document retrieval, allowlisted analytics, both, clarification, or rejection
- Chat UI shows citations, analytics evidence, loading, and errors
- Business users can query but cannot upload

Analytics never executes model-written SQL. Tools are `highest_growth`, `underperforming_geographies`, `month_on_month_revenue`, `top_market_share`, and `therapeutic_area_comparison`.

## Design choices

Chunking uses overlapping character windows (`CHUNK_SIZE` 800, `CHUNK_OVERLAP` 120) so a passage stays readable while boundary sentences appear in the next chunk. Embeddings default to the small OpenAI model name and, without a key, a deterministic hashed bag-of-words vector of the same dimension so tests and the local demo stay offline. pgvector keeps tenant metadata and vectors in one database.

Routing is one typed classifier plus an orchestrator. Separate agents are unnecessary: authorization, retrieval filters, and numeric calculations stay in application code.

## Evaluation

```bash
cd backend
uv run python -m tests.evaluation.run_eval
```

The runner writes `docs/evaluation-results.json` for ten questions covering documents, analytics, combined analysis, insufficient evidence, unauthorized access, and prompt injection.

For an OpenAI-compatible live grounding run, set `PROVIDER_MODE=openai` and
`OPENAI_API_KEY`, then run:

```bash
cd backend
uv run python -m tests.evaluation.run_eval --live
```

Without live provider configuration, the command exits with a clear credential
requirement instead of silently producing a provider report.

## Tests

```bash
cd backend
uv run pytest
```
