from uuid import UUID

from fastapi import HTTPException, status

from app.auth.context import TenantContext


def ensure_tenant_resource(
    context: TenantContext,
    resource_tenant_id: UUID,
) -> None:
    if context.tenant_id != resource_tenant_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found",
        )
