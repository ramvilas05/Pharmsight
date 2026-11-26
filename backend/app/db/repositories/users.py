from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models.role import Role
from app.domain.models.tenant import Tenant
from app.domain.models.user import User


class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_username(self, username: str) -> User | None:
        return self.session.scalar(select(User).where(User.username == username))

    def find_active_by_id_and_tenant(
        self,
        user_id: UUID,
        tenant_id: UUID,
    ) -> tuple[User, Tenant, Role] | None:
        statement = (
            select(User, Tenant, Role)
            .join(Tenant, Tenant.id == User.tenant_id)
            .join(Role, Role.id == User.role_id)
            .where(
                User.id == user_id,
                User.tenant_id == tenant_id,
                User.active.is_(True),
                Tenant.active.is_(True),
            )
        )
        return self.session.execute(statement).first()
