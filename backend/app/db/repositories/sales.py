from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.models.sales_record import SalesRecord


class SalesRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def count_for_tenant(self, tenant_id: UUID) -> int:
        return int(
            self.session.scalar(
                select(func.count())
                .select_from(SalesRecord)
                .where(SalesRecord.tenant_id == tenant_id)
            )
            or 0
        )
