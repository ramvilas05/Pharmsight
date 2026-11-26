from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models.tenant import Tenant


class TenantRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, tenant_id: UUID) -> Tenant | None:
        return self.session.scalar(select(Tenant).where(Tenant.id == tenant_id))

    def get_by_slug(self, slug: str) -> Tenant | None:
        return self.session.scalar(select(Tenant).where(Tenant.slug == slug))
