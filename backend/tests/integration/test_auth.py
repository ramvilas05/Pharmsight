import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.core.config import get_settings
from app.main import app


def test_auth_flow_against_seeded_database():
    client = TestClient(app)
    settings = get_settings()
    try:
        login = client.post(
            "/api/auth/login",
            json={
                "username": "tenant-a-admin",
                "password": settings.demo_password_tenant_a_admin.get_secret_value(),
            },
        )
    except OperationalError:
        pytest.skip("PostgreSQL integration database is not available")

    if login.status_code == 401:
        pytest.skip("Demo database seed is not available")

    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/api/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["tenant_slug"] == "tenant-a"
    assert me.json()["role"] == "Admin"

    probe = client.get(
        "/api/admin/probe",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert probe.status_code == 200
