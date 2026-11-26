from uuid import uuid4

from app.auth.context import TenantContext
from app.auth.policies import is_admin, is_authenticated, is_business_user


def test_role_policies():
    admin = TenantContext(
        user_id=uuid4(),
        tenant_id=uuid4(),
        tenant_slug="tenant-a",
        username="tenant-a-admin",
        role="Admin",
    )
    business = TenantContext(
        user_id=uuid4(),
        tenant_id=admin.tenant_id,
        tenant_slug="tenant-a",
        username="tenant-a-user",
        role="Business User",
    )

    assert is_authenticated(admin)
    assert is_admin(admin)
    assert not is_admin(business)
    assert is_business_user(admin)
    assert is_business_user(business)
