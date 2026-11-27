from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models.chunk import Chunk
from app.domain.models.document import Document
from app.domain.models.embedding import Embedding
from app.domain.models.ingestion_job import IngestionJob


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

    def get_for_tenant(self, tenant_id: UUID, document_id: UUID) -> Document | None:
        return self.session.scalar(
            select(Document).where(
                Document.tenant_id == tenant_id,
                Document.id == document_id,
            )
        )

    def find_by_content_hash(
        self,
        tenant_id: UUID,
        content_hash: str,
    ) -> Document | None:
        return self.session.scalar(
            select(Document).where(
                Document.tenant_id == tenant_id,
                Document.content_hash == content_hash,
            )
        )

    def add(self, document: Document) -> Document:
        self.session.add(document)
        self.session.flush()
        return document

    def delete_chunks_and_embeddings(
        self,
        tenant_id: UUID,
        document_id: UUID,
    ) -> None:
        chunk_ids = list(
            self.session.scalars(
                select(Chunk.id).where(
                    Chunk.tenant_id == tenant_id,
                    Chunk.document_id == document_id,
                )
            )
        )
        if chunk_ids:
            embeddings = self.session.scalars(
                select(Embedding).where(
                    Embedding.tenant_id == tenant_id,
                    Embedding.chunk_id.in_(chunk_ids),
                )
            )
            for embedding in embeddings:
                self.session.delete(embedding)
            chunks = self.session.scalars(
                select(Chunk).where(
                    Chunk.tenant_id == tenant_id,
                    Chunk.id.in_(chunk_ids),
                )
            )
            for chunk in chunks:
                self.session.delete(chunk)
        self.session.flush()


class IngestionJobRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def latest_for_document(
        self,
        tenant_id: UUID,
        document_id: UUID,
    ) -> IngestionJob | None:
        return self.session.scalar(
            select(IngestionJob)
            .where(
                IngestionJob.tenant_id == tenant_id,
                IngestionJob.document_id == document_id,
            )
            .order_by(IngestionJob.created_at.desc())
            .limit(1)
        )

    def list_for_document(
        self,
        tenant_id: UUID,
        document_id: UUID,
    ) -> list[IngestionJob]:
        return list(
            self.session.scalars(
                select(IngestionJob)
                .where(
                    IngestionJob.tenant_id == tenant_id,
                    IngestionJob.document_id == document_id,
                )
                .order_by(IngestionJob.created_at.desc())
            )
        )

    def add(self, job: IngestionJob) -> IngestionJob:
        self.session.add(job)
        self.session.flush()
        return job
