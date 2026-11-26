FROM node:22-alpine AS frontend-build

WORKDIR /workspace/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS backend

WORKDIR /app
ENV UV_HTTP_TIMEOUT=300
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev
COPY backend/app ./app
COPY --from=frontend-build /workspace/frontend/dist ./frontend/dist

EXPOSE 8000
CMD ["sh", "-c", "uv run --locked alembic upgrade head && uv run --locked python -m app.db.seeds && uv run --locked uvicorn app.main:app --host 0.0.0.0 --port 8000"]
