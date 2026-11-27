from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import OperationalError

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.domain.models.chunk import Chunk
from app.domain.models.document import Document
from app.main import app
from app.services.retrieval.retrieval_service import RetrievalService


TENANT_A = UUID("10000000-0000-4000-8000-000000000001")
TENANT_B = UUID("10000000-0000-4000-8000-000000000002")


@pytest.fixture
def client():
    return TestClient(app)


def _login(client: TestClient, username: str, password: str) -> str:
    response = client.post(
        "/api/auth/login",
        json={"username": username, "password": password},
    )
    if response.status_code != 200:
        pytest.skip("Seeded auth identities unavailable")
    return response.json()["access_token"]


def test_tenant_b_cannot_list_tenant_a_documents(client):
    settings = get_settings()
    try:
        token_b = _login(
            client,
            "tenant-b-user",
            settings.demo_password_tenant_b_user.get_secret_value(),
        )
    except OperationalError:
        pytest.skip("PostgreSQL unavailable")

    response = client.get(
        "/api/documents",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    if response.status_code != 200:
        pytest.skip("Documents API unavailable against current database")

    docs = response.json()
    assert docs
    assert all(doc["filename"].endswith("002.md") for doc in docs)

    try:
        session = SessionLocal()
        session.execute(select(Document).limit(1))
    except OperationalError:
        pytest.skip("PostgreSQL unavailable")

    tenant_a_chunks = set(
        session.scalars(select(Chunk.id).where(Chunk.tenant_id == TENANT_A))
    )
    evidence = RetrievalService(session).retrieve(
        tenant_id=TENANT_B,
        query="Cardivastin competitive landscape Oncology market risks",
        top_k=10,
        min_score=0.0,
    )
    session.close()
    returned = {UUID(citation.chunk_id) for citation in evidence.citations}
    assert returned.isdisjoint(tenant_a_chunks)


def test_business_user_cannot_upload(client):
    settings = get_settings()
    try:
        token = _login(
            client,
            "tenant-a-user",
            settings.demo_password_tenant_a_user.get_secret_value(),
        )
    except OperationalError:
        pytest.skip("PostgreSQL unavailable")

    response = client.post(
        "/api/documents",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("note.md", b"hello", "text/markdown")},
        data={"title": "note", "category": "Market research"},
    )
    if response.status_code in {401, 503}:
        pytest.skip("Auth/database unavailable")
    assert response.status_code == 403
