from uuid import UUID

import pytest
from fastapi import HTTPException

from app.api.dependencies.tenant import ensure_tenant_resource
from app.auth.context import TenantContext


def test_cross_tenant_resource_is_hidden():
    context = TenantContext(
        user_id=UUID("20000000-0000-4000-8000-000000000001"),
        tenant_id=UUID("10000000-0000-4000-8000-000000000001"),
        tenant_slug="tenant-a",
        username="tenant-a-user",
        role="Business User",
    )

    with pytest.raises(HTTPException) as error:
        ensure_tenant_resource(
            context,
            UUID("10000000-0000-4000-8000-000000000002"),
        )

    assert error.value.status_code == 404
