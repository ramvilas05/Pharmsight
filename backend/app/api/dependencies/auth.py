from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose.exceptions import JWTError
from sqlalchemy.orm import Session

from app.api.dependencies.database import get_db
from app.auth.context import TenantContext
from app.auth.jwt import decode_access_token
from app.core.config import get_settings
from app.db.repositories.users import UserRepository

bearer = HTTPBearer(auto_error=False)


def get_current_context(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: Session = Depends(get_db),
) -> TenantContext:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    settings = get_settings()
    try:
        payload = decode_access_token(
            credentials.credentials,
            secret=settings.jwt_secret_key.get_secret_value(),
            issuer=settings.jwt_issuer,
        )
        user_id = payload["sub"]
        tenant_id = payload["tenant_id"]
        claim_role = payload["role"]
    except (JWTError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        ) from None

    try:
        from uuid import UUID

        parsed_user_id = UUID(user_id)
        parsed_tenant_id = UUID(tenant_id)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token identity",
        ) from None

    record = UserRepository(session).find_active_by_id_and_tenant(
        parsed_user_id,
        parsed_tenant_id,
    )
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive or unknown identity",
        )

    user, tenant, role = record
    if claim_role != role.name:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identity state changed",
        )

    return TenantContext(
        user_id=user.id,
        tenant_id=tenant.id,
        tenant_slug=tenant.slug,
        username=user.username,
        role=role.name,
    )


def require_admin(
    context: TenantContext = Depends(get_current_context),
) -> TenantContext:
    if context.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator role required",
        )
    return context
