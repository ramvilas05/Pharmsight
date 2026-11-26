from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models.document import Document


class DocumentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_for_tenant(self, tenant_id: UUID) -> list[Document]:
        return list(
            self.session.scalars(
                select(Document)
                .where(Document.tenant_id == tenant_id)
                .order_by(Document.category, Document.filename)
            )
        )
