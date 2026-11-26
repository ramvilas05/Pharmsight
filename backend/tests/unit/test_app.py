import os

from fastapi.testclient import TestClient

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://test:test@localhost/test",
)
os.environ.setdefault("JWT_SECRET_KEY", "a" * 32)
os.environ.setdefault("DEMO_PASSWORD_TENANT_A_ADMIN", "tenant-a-admin-pass")
os.environ.setdefault("DEMO_PASSWORD_TENANT_A_USER", "tenant-a-user-pass")
os.environ.setdefault("DEMO_PASSWORD_TENANT_B_ADMIN", "tenant-b-admin-pass")
os.environ.setdefault("DEMO_PASSWORD_TENANT_B_USER", "tenant-b-user-pass")

from app.main import app


def test_health_endpoint_returns_ready_status():
    client = TestClient(app)

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "service": "pharmsight",
    }
