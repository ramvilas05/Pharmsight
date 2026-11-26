import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_settings_require_database_url_and_jwt_secret(monkeypatch):
    for name in (
        "DATABASE_URL",
        "JWT_SECRET_KEY",
        "DEMO_PASSWORD_TENANT_A_ADMIN",
        "DEMO_PASSWORD_TENANT_A_USER",
        "DEMO_PASSWORD_TENANT_B_ADMIN",
        "DEMO_PASSWORD_TENANT_B_USER",
    ):
        monkeypatch.delenv(name, raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_load_demo_passwords_without_exposing_in_repr():
    settings = Settings(
        _env_file=None,
        database_url="postgresql+psycopg://test:test@localhost/test",
        jwt_secret_key="a" * 32,
        demo_password_tenant_a_admin="tenant-a-admin",
        demo_password_tenant_a_user="tenant-a-user",
        demo_password_tenant_b_admin="tenant-b-admin",
        demo_password_tenant_b_user="tenant-b-user",
    )

    assert "tenant-a-admin" not in repr(settings)
