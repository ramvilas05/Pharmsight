FROM node:22-alpine AS frontend-build

WORKDIR /workspace/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim-bookworm

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

RUN pip install --no-cache-dir "uv>=0.6,<1"
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev
ENV PATH="/app/.venv/bin:$PATH"

COPY backend/app ./app
COPY backend/alembic.ini ./alembic.ini
COPY --from=frontend-build /workspace/frontend/dist ./frontend/dist

EXPOSE 8000
CMD ["sh", "-c", "python -m alembic upgrade head && python -m app.db.seeds && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"]
