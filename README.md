# Pharmsight MVP

## Environment

Copy `.env.example` to `.env` and replace all demo placeholders before startup.
Never commit `.env` or real credentials.

Required variables:

- `DATABASE_URL`
- `JWT_SECRET_KEY`
- `JWT_ALGORITHM`
- `JWT_EXPIRE_MINUTES`
- `JWT_ISSUER`
- `DEMO_PASSWORD_TENANT_A_ADMIN`
- `DEMO_PASSWORD_TENANT_A_USER`
- `DEMO_PASSWORD_TENANT_B_ADMIN`
- `DEMO_PASSWORD_TENANT_B_USER`

## Development setup

Backend:

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm ci
npm run build
npm run dev
```

Docker:

```bash
docker compose up --build
```

The Compose stack uses `pgvector/pgvector:pg16`, runs migrations, and executes the idempotent seed before FastAPI starts.

## Database commands

```bash
cd backend
uv run alembic upgrade head
uv run python -m app.db.seeds
```

## Demo accounts

Each tenant has an Admin and Business User:

- Tenant A: `tenant-a-admin`, `tenant-a-user`
- Tenant B: `tenant-b-admin`, `tenant-b-user`

Passwords are configured only through `DEMO_PASSWORD_*` environment variables. The README does not contain password values.
