from app.auth.context import TenantContext


def is_authenticated(context: TenantContext) -> bool:
    return bool(context.user_id and context.tenant_id)


def is_admin(context: TenantContext) -> bool:
    return context.role == "Admin"


def is_business_user(context: TenantContext) -> bool:
    return context.role in {"Admin", "Business User"}
