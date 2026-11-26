from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_context, require_admin
from app.api.dependencies.database import get_db
from app.auth.context import TenantContext
from app.auth.jwt import create_access_token
from app.auth.passwords import verify_password
from app.core.config import get_settings
from app.db.repositories.users import UserRepository
from app.domain.schemas.auth import (
    CurrentUserResponse,
    LoginRequest,
    TokenResponse,
)

router = APIRouter(prefix="/api", tags=["auth"])


@router.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, session: Session = Depends(get_db)) -> TokenResponse:
    user = UserRepository(session).find_by_username(payload.username)
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    session.refresh(user)
    role = user.role
    tenant = user.tenant
    if not user.active or not tenant.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Identity inactive",
        )

    settings = get_settings()
    token = create_access_token(
        subject=str(user.id),
        tenant_id=str(user.tenant_id),
        role=role.name,
        secret=settings.jwt_secret_key.get_secret_value(),
        issuer=settings.jwt_issuer,
        expires_delta=timedelta(minutes=settings.jwt_expire_minutes),
    )
    return TokenResponse(access_token=token)


@router.get("/me", response_model=CurrentUserResponse)
def me(context: TenantContext = Depends(get_current_context)) -> CurrentUserResponse:
    return CurrentUserResponse(
        user_id=str(context.user_id),
        tenant_id=str(context.tenant_id),
        tenant_slug=context.tenant_slug,
        username=context.username,
        role=context.role,
    )


@router.get("/admin/probe")
def admin_probe(context: TenantContext = Depends(require_admin)) -> dict[str, str]:
    return {
        "status": "authorized",
        "tenant_slug": context.tenant_slug,
    }
