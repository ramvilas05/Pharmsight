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


def test_health_response_has_correlation_id():
    client = TestClient(app)

    response = client.get(
        "/api/health",
        headers={"X-Correlation-ID": "verification-123"},
    )

    assert response.status_code == 200
    assert response.headers["X-Correlation-ID"] == "verification-123"


def test_unknown_route_has_stable_error_shape():
    client = TestClient(app, raise_server_exceptions=False)

    response = client.get("/api/not-a-real-route")

    assert response.status_code == 404
    payload = response.json()
    assert payload["error"]["code"] == "HTTP_404"
    assert payload["error"]["message"]
    assert payload["error"]["correlation_id"]
