import os

from fastapi.testclient import TestClient

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://test:test@localhost/test",
)
os.environ.setdefault("JWT_SECRET_KEY", "a" * 32)
os.environ.setdefault("DEMO_PASSWORD_TENANT_A_ADMIN", "admin1")
os.environ.setdefault("DEMO_PASSWORD_TENANT_A_USER", "user1")
os.environ.setdefault("DEMO_PASSWORD_TENANT_B_ADMIN", "admin1")
os.environ.setdefault("DEMO_PASSWORD_TENANT_B_USER", "user1")

from app.main import app


def test_health_endpoint_returns_ready_status():
    client = TestClient(app)

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "service": "pharmsight",
    }
